from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import send_mail
from django.utils import timezone
from .models import Event, Registration
from .forms import RegistrationForm, ContactForm
from django.contrib import messages
from django.urls import reverse
import logging

# Create your views here.
logger = logging.getLogger(__name__)

def home(request):
    events = Event.objects.filter(is_published=True, date__gte=timezone.now()).order_by('date')[:3]
    return render(request, 'home.html', {'events': events})

def event_list(request):
    events = Event.objects.filter(is_published=True, date__gte=timezone.now()).order_by('date')
    return render(request, 'event_list.html', {'events': events})

def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk, is_published=True, date__gte=timezone.now())
    if request.method == 'POST':
        form = RegistrationForm(request.POST, event=event)
        if form.is_valid():
            if event.capacity and event.registrations.exclude(status='canceled').count() >= event.capacity:
                form.add_error(None, 'К сожалению, все места на это мероприятие уже заняты.')
            else:
                registration = form.save(commit=False)
                registration.event = event
                registration.save()
                confirm_url = request.build_absolute_uri(reverse('confirm_registration', args=[registration.token]))
                try:
                    send_mail(
                        subject=f'Подтверждение регистрации: {event.title}',
                        message=f'Привет, {registration.name}!\n\nВы подали заявку на "{event.title}".\nЧтобы подтвердить участие, перейдите по ссылке:\n{confirm_url}\n\nЕсли вы не подавали заявку, просто проигнорируйте это письмо.',
                        from_email='noreply@eventhub.com',
                        recipient_list=[registration.email],
                        fail_silently=False,
                    )
                except Exception as e:
                    logger.error(f'Ошибка отправки письма на {registration.email}: {e}')
                messages.success(request, 'Спасибо! Ваша заявка принята. Проверьте почту.')
                return redirect('event_detail', pk=event.id)
    else:
        form = RegistrationForm(event=event)  
    return render(request, 'event_detail.html', {'event': event, 'form': form})

def contacts(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Спасибо! Ваше сообщение отправлено. Мы свяжемся с вами.')
            return redirect('contacts')
    else:
        form = ContactForm()
    
    return render(request, 'contacts.html', {'form': form})

def about(request):
    return render(request, 'about.html')

def confirm_registration(request, token):
    registration = get_object_or_404(Registration, token=token)
    registration.status = 'confirmed'
    registration.save()
    messages.success(request, 'Ваша регистрация успешно подтверждена! Ждем вас на мероприятии.')
    return redirect('event_detail', pk=registration.event.id)