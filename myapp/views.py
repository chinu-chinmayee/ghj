
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
import json
import re
import os

from pytube import YouTube
from youtube_transcript_api import YouTubeTranscriptApi
from openai import OpenAI


# ==========================
# Home
# ==========================
@login_required
def home(request):
    return render(request, "index.html")


# ==========================
# Generate Blog
# ==========================
@login_required
def generate_blog(request):
    if request.method != "POST":
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    try:
        data = json.loads(request.body)
        yt_link = data.get('link')
        if not yt_link:
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid data sent'}, status=400)

    # Get transcript
    transcription = get_transcript(yt_link)
    if not transcription:
        return JsonResponse({'error': 'Failed to get transcript'}, status=500)

    # Generate blog
    blog_content = generate_blog_from_transcription(transcription)
    if not blog_content:
        return JsonResponse({'error': 'Failed to generate blog article'}, status=500)

    return JsonResponse({'content': blog_content})


# ==========================
# YouTube Helpers
# ==========================
def yt_title(link):
    try:
        yt = YouTube(link)
        return yt.title
    except:
        return "Untitled Video"


def extract_video_id(link):
    """
    Extracts YouTube video ID from URL
    """
    match = re.search(r"(?:v=|youtu\.be/)([^&]+)", link)
    return match.group(1) if match else None


def get_transcript(link):
    try:
        video_id = extract_video_id(link)
        if not video_id:
            return None

        transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=['en'])
        return " ".join([item['text'] for item in transcript])
    except:
        return None


# ==========================
# OpenAI Blog Generator
# ==========================
client = OpenAI()  # API key loaded from environment variable


def generate_blog_from_transcription(transcription):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "user",
                    "content": f"""
                    Based on the following YouTube video transcription,
                    write a detailed, engaging, and well-structured blog article.
                    Make it sound natural and professional, not like a transcript.

                    Transcription:
                    {transcription}
                    """
                }
            ],
            max_tokens=1500,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except:
        return None


# ==========================
# Authentication
# ==========================
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('/')
        else:
            return render(request, 'login.html', {
                'error_message': 'Invalid username or password'
            })

    return render(request, "login.html")


def user_signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        repeat_password = request.POST.get('repeatPassword')

        if password != repeat_password:
            return render(request, 'signup.html', {
                'error_message': 'Passwords do not match'
            })

        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            login(request, user)
            return redirect('/')
        except:
            return render(request, 'signup.html', {
                'error_message': 'Username already exists'
            })

    return render(request, "signup.html")


def user_logout(request):
    logout(request)
    return redirect('/login/')