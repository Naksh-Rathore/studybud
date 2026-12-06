from django.shortcuts import render

def home(request):
    return render(request=request, template_name="home.html")

def room(request):
    return render(request=request, template_name="room.html")