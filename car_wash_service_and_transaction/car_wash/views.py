from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.template import loader
from django.contrib import messages
from .models import customer, service, Transaction
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
 
 


# ─────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────
def main(request):
    context = {
        'total_customers':     customer.objects.count(),
        'total_services':      service.objects.filter(is_active=True).count(),
        'total_transactions':  Transaction.objects.count(),
        'recent_transactions': Transaction.objects.select_related('customer', 'service')[:5],
    }
    return render(request, 'main.html', context)


# ─────────────────────────────────────────────
#  CUSTOMERS
# ─────────────────────────────────────────────
def customer_list(request):
    customers = customer.objects.all()
    return render(request, 'customers_list.html', {'customer_list': customers})


def add_customer(request):
    if request.method == 'POST':
        firstname     = request.POST.get('first_name',    '').strip()
        middlename    = request.POST.get('middle_name',   '').strip()
        lastname      = request.POST.get('last_name',     '').strip()
        address       = request.POST.get('address',       '').strip()
        contactnumber = request.POST.get('contact_number','').strip()

        if not firstname or not lastname:
            messages.error(request, 'First name and last name are required.')
            return render(request, 'add_customer.html', {'post': request.POST})

        customer.objects.create(
            firstname=firstname,
            middlename=middlename,
            lastname=lastname,
            address=address,
            contactnumber=contactnumber or None,
        )
        messages.success(request, f'Customer {firstname} {lastname} added successfully.')
        return redirect('customer_list')

    return render(request, 'add_customer.html')


def details(request, id):
    label    = get_object_or_404(customer, id=id)
    template = loader.get_template('customer_details.html')
    context  = {'customer_list': label}
    return HttpResponse(template.render(context, request))


# ─────────────────────────────────────────────
#  SERVICES
# ─────────────────────────────────────────────
def service_list(request):
    services = service.objects.all()
    new_id   = request.GET.get('new_id', '')
    return render(request, 'service_list.html', {
        'service_list': services,
        'new_id': new_id,
    })


def service_new(request):
    if request.method == 'POST':
        name        = request.POST.get('name',        '').strip()
        description = request.POST.get('description', '').strip()
        price       = request.POST.get('price',       '').strip()

        if not name or not price:
            messages.error(request, 'Service name and price are required.')
            return render(request, 'service_new.html', {
                'post': request.POST,
                'service_list': service.objects.all(),
            })

        try:
            price = float(price)
            if price < 0:
                raise ValueError
        except ValueError:
            messages.error(request, 'Enter a valid positive price.')
            return render(request, 'service_new.html', {
                'post': request.POST,
                'service_list': service.objects.all(),
            })

        new_service = service.objects.create(name=name, description=description, price=price)
        messages.success(request, f'Service "{name}" created successfully.')
        return redirect(f'/service/?new_id={new_service.id}')

    return render(request, 'service_new.html', {
        'service_list': service.objects.all(),
    })


def service_edit(request, pk):
    svc = get_object_or_404(service, pk=pk)

    if request.method == 'POST':
        svc.name        = request.POST.get('name',        svc.name).strip()
        svc.description = request.POST.get('description', svc.description).strip()
        price           = request.POST.get('price', '').strip()

        try:
            svc.price = float(price)
        except ValueError:
            messages.error(request, 'Enter a valid price.')
            return render(request, 'service_edit.html', {'service': svc})

        svc.is_active = request.POST.get('is_active') == 'on'
        svc.save()
        messages.success(request, f'Service "{svc.name}" updated.')
        return redirect('service_list')

    return render(request, 'service_edit.html', {'service': svc})


# ─────────────────────────────────────────────
#  TRANSACTIONS
# ─────────────────────────────────────────────
def transaction_list(request):
    transactions = Transaction.objects.select_related('customer', 'service').all()
    new_id       = request.GET.get('new_id', '')
    return render(request, 'transaction_list.html', {
        'transactions': transactions,
        'new_id': new_id,
    })


def transaction_new(request):
    customers = customer.objects.all()
    services  = service.objects.filter(is_active=True)

    if request.method == 'POST':
        customer_id   = request.POST.get('customer',      '').strip()
        service_id    = request.POST.get('service',       '').strip()
        vehicle_plate = request.POST.get('vehicle_plate', '').strip()
        vehicle_type  = request.POST.get('vehicle_type',  '').strip()
        notes         = request.POST.get('notes',         '').strip()

        if not customer_id or not service_id or not vehicle_plate:
            messages.error(request, 'Customer, service, and vehicle plate are required.')
            return render(request, 'transaction_new.html', {
                'customers': customers,
                'services':  services,
                'post':      request.POST,
            })

        c = get_object_or_404(customer, pk=customer_id)
        s = get_object_or_404(service,  pk=service_id)

        new_tx = Transaction.objects.create(
            customer=c,
            service=s,
            vehicle_plate=vehicle_plate.upper(),
            vehicle_type=vehicle_type,
            amount=s.price,
            notes=notes,
        )
        messages.success(request, 'Transaction recorded successfully.')
        return redirect(f'/transactions/?new_id={new_tx.id}')

    return render(request, 'transaction_new.html', {
        'customers': customers,
        'services':  services,
    })


def transaction_detail(request, pk):
    tx = get_object_or_404(
        Transaction.objects.select_related('customer', 'service'), pk=pk
    )
    return render(request, 'transaction_detail.html', {'transaction': tx})


def transaction_update_status(request, pk):
    tx = get_object_or_404(Transaction, pk=pk)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Transaction.STATUS_CHOICES):
            tx.status = status
            tx.save()
            messages.success(request, 'Status updated.')
    return redirect('transaction_detail', pk=pk)












def portal_register(request):
    if request.user.is_authenticated:
        return redirect('portal_home')
 
    if request.method == 'POST':
        firstname     = request.POST.get('first_name',    '').strip()
        middlename    = request.POST.get('middle_name',   '').strip()
        lastname      = request.POST.get('last_name',     '').strip()
        address       = request.POST.get('address',       '').strip()
        contactnumber = request.POST.get('contact_number','').strip()
        username      = request.POST.get('username',      '').strip()
        password      = request.POST.get('password',      '')
        password2     = request.POST.get('password2',     '')
 
        if not firstname or not lastname or not username or not password:
            messages.error(request, 'All required fields must be filled in.')
            return render(request, 'portal/register.html', {'post': request.POST})
 
        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'portal/register.html', {'post': request.POST})
 
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken. Please choose another.')
            return render(request, 'portal/register.html', {'post': request.POST})
 
        user = User.objects.create_user(username=username, password=password)
        customer.objects.create(
            user=user,
            firstname=firstname,
            middlename=middlename,
            lastname=lastname,
            address=address,
            contactnumber=contactnumber or None,
        )
        login(request, user)
        messages.success(request, f'Welcome, {firstname}! Your account has been created.')
        return redirect('portal_home')
 
    return render(request, 'portal/register.html')
 
 
def portal_login(request):
    if request.user.is_authenticated:
        return redirect('portal_home')
 
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user     = authenticate(request, username=username, password=password)
 
        if user is not None:
            login(request, user)
            return redirect('portal_home')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'portal/login.html', {'post': request.POST})
 
    return render(request, 'portal/login.html')
 
 
def portal_logout(request):
    logout(request)
    return redirect('portal_login')
 
 
@login_required(login_url='/portal/login/')
def portal_home(request):
    try:
        c = request.user.customer
    except customer.DoesNotExist:
        return redirect('portal_login')
 
    services     = service.objects.filter(is_active=True)
    transactions = c.transactions.select_related('service').all()
    return render(request, 'portal/home.html', {
        'customer':     c,
        'services':     services,
        'transactions': transactions,
    })
 
 
@login_required(login_url='/portal/login/')
def portal_book(request):
    try:
        c = request.user.customer
    except customer.DoesNotExist:
        return redirect('portal_login')
 
    services = service.objects.filter(is_active=True)
 
    if request.method == 'POST':
        service_id    = request.POST.get('service',       '').strip()
        vehicle_plate = request.POST.get('vehicle_plate', '').strip()
        vehicle_type  = request.POST.get('vehicle_type',  '').strip()
        notes         = request.POST.get('notes',         '').strip()
 
        if not service_id or not vehicle_plate:
            messages.error(request, 'Service and vehicle plate are required.')
            return render(request, 'portal/book.html', {
                'services': services, 'post': request.POST
            })
 
        s = get_object_or_404(service, pk=service_id)
        Transaction.objects.create(
            customer=c,
            service=s,
            vehicle_plate=vehicle_plate.upper(),
            vehicle_type=vehicle_type,
            amount=s.price,
            notes=notes,
        )
        messages.success(request, 'Your booking has been submitted successfully!')
        return redirect('portal_home')
 
    return render(request, 'portal/book.html', {'services': services})