from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm

from .models import Room, Topic, Message
from .forms import RoomForm, UserForm

# rooms = [
#     { "id": 0, "name": "JWT Refresh Token Cycling"},
#     { "id": 1, "name": "Rust in Embedded Systems"},
#     { "id": 2, "name": "Linux Syscalls 101"},
# ]

def login_page(request):
    page = 'login'

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = User.objects.get(username=username)
        except:
            messages.error(request, "User does not exist")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Username or password does not exist.")

    context = { "page": page }
    return render(request, "base/login_register.html", context)

def logout_user(request):
    logout(request)
    return redirect("home")

def register_user(request):
    page = "register"
    form = UserCreationForm()

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False) # Gives back a model object, doesn't save it in the DB yet 
            user.username.lower()

            user.save()
            login(request, user) # Log the user in as well as registering

            return redirect("home")

        else:
            messages.error(request, "An error occured during registration.")

    context = { "page": page, "form": form }
    return render(request, "base/login_register.html", context)

def home(request):
    # If q is None, then set to "" otherwise set to request.GET.get("q")
    q = request.GET.get("q") if request.GET.get("q") != None else ""
    topics = Topic.objects.all()[0:5]

    # Using __icontains as it will show all rooms if q is None as every string has ""
    rooms = Room.objects.filter(
        Q(topic__name__icontains=q) |
        Q(name__icontains=q) |
        Q(description__icontains=q)
    )[0:10]

    room_messages = Message.objects.filter(
        Q(room__topic__name__icontains=q) # Makes the activity feed differ per the topic they are searching for
    )[0:10]

    # We want the rooms you can see, not the ones in total so we are using "rooms" instead of "Room.object"
    room_count = rooms.count()

    context = { "rooms": rooms, "topics": topics, "room_count": room_count, "room_messages": room_messages }
    return render(request, "base/home.html", context)

def room(request, pk):
    room = Room.objects.get(pk=pk)
    participants = room.participants.all() # Not using set as we specified a related_name

    # Gives the messages related to "room"
    room_messages = room.message_set.all()

    if request.method == "POST":
        # Using .create instead of a form because there is only one field that the user provides, so it would be overkill to use a form
        # Using a form would be better if images, file uploads, profanity filters
        message = Message.objects.create(
            user=request.user,
            room=room,
            body=request.POST.get("body")
        )
        room.participants.add(request.user)

        return redirect("room", pk=room.id)

    context = { "room": room, "room_messages": room_messages, "participants": participants }
    return render(request, "base/room.html", context)

def user_profile(request, pk):
    user = User.objects.get(pk=pk)
    rooms = user.room_set.all()
    room_messages = user.message_set.all()
    topics = Topic.objects.all()

    context = { "user": user, "rooms": rooms, "room_messages": room_messages, "topics": topics, }
    return render(request, "base/profile.html", context)

@login_required(login_url="login")
def create_room(request):
    form = RoomForm()
    topics = Topic.objects.all()

    # If it is a POST request then it does the creation logic, otherwise displays an empty form
    # The POST request is called by the form submission on the template side
    if request.method == "POST":
        topic_name = request.POST.get("topic")
        topic, created = Topic.objects.get_or_create(name=topic_name)

        Room.objects.create(
            host=request.user,
            topic=topic,
            name=request.POST.get("name"),
            description=request.POST.get("description")
        )

        return redirect("home")

    context = { 'form': form, "topics": topics }
    return render(request, "base/room_form.html", context)

@login_required(login_url="login")
def update_room(request, pk):
    room = Room.objects.get(pk=pk)
    form = RoomForm(instance=room) # Prefilled with the room's value
    topics = Topic.objects.all()

    if request.user != room.host:
        return HttpResponse("You are not allowed here.  ")

    if request.method == "POST":
        topic_name = request.POST.get("topic")
        topic, created = Topic.objects.get_or_create(name=topic_name)

        room.name = request.POST.get("name")
        room.description = request.POST.get("description")
        room.topic = topic

        room.save()
        return redirect("home")

    context = { 'form': form, "topics": topics }
    return render(request, "base/room_form.html", context)

def delete_room(request, pk):
    room = Room.objects.get(pk=pk)

    if request.method == "POST":
        room.delete()
        return redirect("home")

    return render(request, "base/delete.html", { "obj": room.name })

@login_required(login_url="login")
def delete_message(request, pk):
    message = Message.objects.get(pk=pk)

    if request.user != message.user:
        return HttpResponse("You are not allowed here.")

    if request.method == "POST":
        message.delete()
        return redirect("room", message.room.id)

    return render(request, "base/delete.html", { "obj": message.body })

@login_required(login_url="login")
def update_user(request):
    user = request.user
    form = UserForm(instance=user)

    if request.method == "POST":
        form = UserForm(request.POST, instance=user)

        if form.is_valid():
            form.save()
            return redirect("user-profile", pk=user.id)

    context = { "form": form }
    return render(request, "base/update_user.html", context)

def topics_page(request):
    q = request.GET.get("q") if request.GET.get("q") != None else ""
    topics = Topic.objects.filter(name__icontains=q)

    context = { "topics": topics }
    return render(request, "base/topics.html", context)

def activity_page(request):
    room_messages = Message.objects.all()[0:5]

    context = { "room_messages": room_messages }
    return render(request, "base/activity.html", context)