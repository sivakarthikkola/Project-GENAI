import os
from django.shortcuts import render, redirect
from django.contrib import messages
from users.models import UserRegistrationModel
from dotenv import load_dotenv

load_dotenv()

# Admin credentials from environment variables
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin')


def adminLoginCheck(request):
    if request.method == 'POST':
        usrid = request.POST.get('loginid')
        pswd = request.POST.get('password')

        if usrid == ADMIN_USERNAME and pswd == ADMIN_PASSWORD:
            request.session['loggeduser'] = usrid
            return redirect('AdminHome')
        else:
            messages.error(request, 'Invalid login ID or password')
            return render(request, 'AdminLogin.html')

    return render(request, 'AdminLogin.html')

def adminHome(request):
    return render(request, 'admins/AdminHome.html')

def RegisterUsersView(request):
    data = UserRegistrationModel.objects.all()
    return render(request,'admins/viewregister.html',{'data':data})


def activateUser(request):
    if request.method == 'GET':
        id = request.GET.get('uid')
        status = 'activated'
        print("PID = ", id, status)
        UserRegistrationModel.objects.filter(id=id).update(status=status)
        data = UserRegistrationModel.objects.all()
        return render(request,'admins/viewregister.html',{'data':data})



def DeactivateUsers(request):
    if request.method == 'GET':
        uid = request.GET.get('uid')
        if uid:
            print("Deactivating user ID = ", uid)
            UserRegistrationModel.objects.filter(id=uid).update(status='deactivated')
        else:
            print("No user ID provided for deactivation.")

        data = UserRegistrationModel.objects.all()
        return render(request, 'admins/viewregister.html', {'data': data})
    



def deleteUser(request):
    if request.method == 'GET':
        id = request.GET.get('uid')
        
        #print("PID = ", id, status)
        UserRegistrationModel.objects.filter(id=id).delete()
        data = UserRegistrationModel.objects.all()
        return render(request,'admins/viewregister.html',{'data':data})
    