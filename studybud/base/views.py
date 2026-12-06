from django.shortcuts import render

rooms = [
    { "id": 0, "name": "JWT Refresh Token Cycling"},
    { "id": 1, "name": "Rust in Embedded Systems"},
    { "id": 2, "name": "Linux Syscalls 101"},
]

def home(request):
    return render(request, "base/home.html")

def room(request):
    context = { "rooms": rooms }
    return render(request, "base/room.html", context)