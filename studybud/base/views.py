from django.shortcuts import render

from .models import Room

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