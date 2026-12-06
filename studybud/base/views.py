from django.shortcuts import render

rooms = [
    { "id": 0, "name": "JWT Refresh Token Cycling"},
    { "id": 1, "name": "Rust in Embedded Systems"},
    { "id": 2, "name": "Linux Syscalls 101"},
]

def home(request):
    context = { "rooms": rooms }
    return render(request, "base/home.html", context)

def room(request, pk):
    room = None
    for i in rooms:
        # Using this instead of rooms[id] since the ID isn't always the same as its list index
        if (int(pk) == i["id"]):
            room = i

    context = { "room": room }
    return render(request, "base/room.html", context)