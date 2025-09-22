from django.shortcuts import render, redirect
from django.contrib import messages, auth
from django.contrib.auth import get_user_model
User = get_user_model()
from student.models import Trainer

def Register_user(request):
    if request.method == "POST":
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role')
        country = request.POST.get('country')
        state = request.POST.get('state')
        district = request.POST.get('district')



        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return redirect('register')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
            role=role,
            country=country,
            state=state,
            district=district
        )

        if role == 'trainer':
            Trainer.objects.create(
                name=f"{first_name} {last_name}",
                user=user,
                bio='',
                skype_id='',
                whatsapp_number=''
            )

        messages.success(request, 'Registration successful!')
        return redirect('login')

    return render(request, 'register_temp.html')


def loginUser(request):

    if request.method=='POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user=auth.authenticate(username=username,password=password)

        if user is not None:
            auth.login(request, user)
            if user.role == 'student':
                return redirect('student_dashboard')
            elif user.role == 'trainer':
                return redirect('trainer_dashboard')
            elif user.role == 'manager':
                return redirect('manager_dashboard')
            else:
                return redirect('default_dashboard')
        else:
            messages.error(request, 'Invalid login details')
            return render(request, 'login_temp.html')

    return render(request, 'login_temp.html')

def logOut(request):
    auth.logout(request)
    return redirect('login')




