from django.shortcuts import render, get_object_or_404, redirect
from django.core.mail import send_mail
from django.utils import timezone
from .models import Event, Registration
from .forms import RegistrationForm

# Create your views here.
from .models import Event

def event_list(request):
    events = Event.objects.filter(is_published=True, date__gte=timezone.now()).order_by('date')
    return render(request, 'event_list.html', {'events': events})

def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk, is_published=True, date__gte=timezone.now())
    if request.method == 'POST':
        form = RegistrationForm(request.POST, event=event)
        if form.is_valid():
            if event.capacity and event.registrations.count() >= event.capacity:
                form.add_error(None, 'К сожалению, все места на это мероприятие уже заняты.')
            else:
                registration = form.save(commit=False)
                registration.event = event
                registration.save()
                try:
                    send_mail(
                        subject=f'Подтверждение регистрации: {event.title}',
                        message=f'Привет, {registration.name}!\n\nВаша заявка на мероприятие "{event.title}" на {event.date} принята. Статус: Новая.',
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
    return render(request, 'event_details.html', {'event': event, 'form': form})