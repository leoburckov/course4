from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.core.cache import cache
from .models import Client, Message, Mailing, MailingAttempt
from .forms import ClientForm, MessageForm, MailingForm


# Client CRUD
@login_required
def client_list(request):
    clients = Client.objects.filter(owner=request.user)
    return render(request, 'mailing/client_list.html', {'clients': clients})


@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.owner = request.user
            client.save()
            messages.success(request, 'Клиент успешно создан!')
            return redirect('client_list')
    else:
        form = ClientForm()
    return render(request, 'mailing/client_form.html', {'form': form, 'title': 'Создать клиента'})


@login_required
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Клиент успешно обновлен!')
            return redirect('client_list')
    else:
        form = ClientForm(instance=client)
    return render(request, 'mailing/client_form.html', {'form': form, 'title': 'Редактировать клиента'})


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk, owner=request.user)
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Клиент успешно удален!')
        return redirect('client_list')
    return render(request, 'mailing/client_confirm_delete.html', {'client': client})


# Message CRUD
@login_required
def message_list(request):
    messages_list = Message.objects.filter(owner=request.user)
    return render(request, 'mailing/message_list.html', {'messages': messages_list})


@login_required
def message_create(request):
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.owner = request.user
            message.save()
            messages.success(request, 'Сообщение успешно создано!')
            return redirect('message_list')
    else:
        form = MessageForm()
    return render(request, 'mailing/message_form.html', {'form': form, 'title': 'Создать сообщение'})


@login_required
def message_update(request, pk):
    message = get_object_or_404(Message, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = MessageForm(request.POST, instance=message)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сообщение успешно обновлено!')
            return redirect('message_list')
    else:
        form = MessageForm(instance=message)
    return render(request, 'mailing/message_form.html', {'form': form, 'title': 'Редактировать сообщение'})


@login_required
def message_delete(request, pk):
    message = get_object_or_404(Message, pk=pk, owner=request.user)
    if request.method == 'POST':
        message.delete()
        messages.success(request, 'Сообщение успешно удалено!')
        return redirect('message_list')
    return render(request, 'mailing/message_confirm_delete.html', {'message': message})


# Mailing CRUD
@login_required
def mailing_list(request):
    mailings = Mailing.objects.filter(owner=request.user)
    return render(request, 'mailing/mailing_list.html', {'mailings': mailings})


@login_required
def mailing_create(request):
    if request.method == 'POST':
        form = MailingForm(request.POST, user=request.user)
        if form.is_valid():
            mailing = form.save(commit=False)
            mailing.owner = request.user
            mailing.save()
            form.save_m2m()
            messages.success(request, 'Рассылка успешно создана!')
            return redirect('mailing_list')
    else:
        form = MailingForm(user=request.user)
    return render(request, 'mailing/mailing_form.html', {'form': form, 'title': 'Создать рассылку'})


@login_required
def mailing_update(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)
    if request.method == 'POST':
        form = MailingForm(request.POST, instance=mailing, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Рассылка успешно обновлена!')
            return redirect('mailing_list')
    else:
        form = MailingForm(instance=mailing, user=request.user)
    return render(request, 'mailing/mailing_form.html', {'form': form, 'title': 'Редактировать рассылку'})


@login_required
def mailing_delete(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)
    if request.method == 'POST':
        mailing.delete()
        messages.success(request, 'Рассылка успешно удалена!')
        return redirect('mailing_list')
    return render(request, 'mailing/mailing_confirm_delete.html', {'mailing': mailing})


@login_required
def mailing_start(request, pk):
    """Запуск рассылки - упрощенная версия без Celery"""
    mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)
    if mailing.status == Mailing.STATUS_CREATED:
        mailing.status = Mailing.STATUS_STARTED
        mailing.save()

        # Временная реализация без Celery
        # В реальном проекте здесь будет: send_mailing.delay(mailing.id)

        messages.success(request, 'Рассылка запущена! Статус изменен.')
    return redirect('mailing_list')


@login_required
def attempt_list(request):
    attempts = MailingAttempt.objects.filter(mailing__owner=request.user)
    return render(request, 'mailing/attempt_list.html', {'attempts': attempts})


def home(request):
    # Кешируем статистику на 5 минут
    cache_key = 'mailing_stats'
    stats = cache.get(cache_key)

    if not stats:
        total_mailings = Mailing.objects.count()
        active_mailings = Mailing.objects.filter(status=Mailing.STATUS_STARTED).count()
        unique_clients = Client.objects.values('email').distinct().count()

        stats = {
            'total_mailings': total_mailings,
            'active_mailings': active_mailings,
            'unique_clients': unique_clients,
        }
        cache.set(cache_key, stats, 300)  # 5 минут

    return render(request, 'home.html', stats)