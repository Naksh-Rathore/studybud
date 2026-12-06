from django.shortcuts import render, redirect

from .models import Room
from .forms import RoomForm

# rooms = [
#     { "id": 0, "name": "JWT Refresh Token Cycling"},
#     { "id": 1, "name": "Rust in Embedded Systems"},
#     { "id": 2, "name": "Linux Syscalls 101"},
# ]

def home(request):
    context = { "rooms": Room.objects.all() }
    return render(request, "base/home.html", context)

def room(request, pk):
    room = Room.objects.get(pk=pk)
    context = { "room": room }
    return render(request, "base/room.html", context)

def create_room(request):
    form = RoomForm()

    # If it is a POST request then it does the creation logic, otherwise displays an empty form
    # The POST request is called by the form submission on the template side
    if request.method == "POST":
        form = RoomForm(request.POST) # Makes the form with the given data from the request

        if form.is_valid():
            form.save()
            return redirect("home")

    context = { 'form': form }
    return render(request, "base/room_form.html", context)