from django import forms
from .models import Registration
from .models import ContactMessage

class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ['name', 'email', 'phone', 'comment']
        labels = {
            'name': 'Имя',
            'email': 'Email',
            'phone': 'Телефон',
            'comment': 'Комментарий',
        }
        
        
    def __init__(self, *args, event=None, **kwargs):
        self.event = event
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            email = email.lower()
            if self.event and Registration.objects.filter(event=self.event, email=email).exists():
                raise forms.ValidationError('Вы уже зарегистрированы на это мероприятие.')
        return email
    
class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        labels = {
            'name': 'Ваше имя',
            'email': 'Email',
            'message': 'Сообщение',
        }