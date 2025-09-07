import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import threading
import sys
import time
import wikipedia
import urllib.parse
import os
import requests
import platform
import psutil
import GPUtil
import subprocess
import cv2
import time
import random
OPENWEATHER_API_KEY = ""
user_mood = None
conversation_history = []
def mini_chatbot(command):
    global user_mood, conversation_history
    command = command.lower().strip()
    conversation_history.append(command)
    if any(word in command for word in ["hi", "hello", "hey", "good morning", "good evening"]):
        speak(random.choice([
            "Hey there!",
            "Hello! How can I assist you today?",
            "Good to hear from you!"
        ]))
        return True
    elif "i am sad" in command or "i'm feeling sad" in command:
        user_mood = "sad"
        speak(random.choice([
            "I'm really sorry you're feeling that way. I'm here for you.",
            "Sadness is okay — do you want me to cheer you up with a joke or a song?",
            "I'm sending good vibes your way. You are not alone."
        ]))
        return True
    elif "i'm happy" in command or "i am happy" in command:
        user_mood = "happy"
        speak("That's great to hear! Keep smiling.")
        return True

    elif "i'm angry" in command or "i am angry" in command:
        user_mood = "angry"
        speak("I understand. Want to vent, or should I distract you with something fun?")
        return True

    elif "what's my mood" in command:
        if user_mood:
            speak(f"You told me you're feeling {user_mood}.")
        else:
            speak("You haven't told me your mood yet.")
        return True
    elif "who are you" in command or "what are you" in command:
        speak("I'm your assistant Jarvis, a simple yet smart AI companion. Here to help you, always.")
        return True
    elif "who develop you" in command or "who build you" in command or " who created you" in command or "who is your boss" in command:
        speak("I'm your assistant Jarvis, a simple yet smart AI companion. Here to help you, always.")
        return True
    elif "joke" in command:
        jokes = [
            "What do you call fake spaghetti? An impasta.",
            "Why did the math book look sad? It had too many problems.",
            "Why don't eggs tell jokes? They'd crack each other up."
        ]
        speak(random.choice(jokes))
        return True
    elif "fun fact" in command or "tell me something" in command:
        facts = [
            "Cats can make over 100 vocal sounds.",
            "Your nose can remember 50,000 different scents.",
            "A group of flamingos is called a 'flamboyance'."
        ]
        speak(random.choice(facts))
        return True
    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"The time is {current_time}")
        return True

    elif "date" in command:
        current_date = datetime.datetime.now().strftime("%A, %d %B %Y")
        speak(f"Today is {current_date}")
        return True
    elif "i'm bored" in command or "what should i do" in command:
        options = [
            "How about I tell you a joke?",
            "Want to hear a fun fact?",
            "Maybe take a walk or stretch a bit?",
            "We could play a guessing game."
        ]
        speak(random.choice(options))
        return True
    elif "play game" in command or "guessing game" in command:
        number = random.randint(1, 5)
        speak("I'm thinking of a number between 1 and 5. Try to guess it.")
        guess = take_command()
        if guess.isdigit() and int(guess) == number:
            speak("Wow! You guessed it right.")
        else:
            speak(f"Oops! I was thinking of {number}. Better luck next time.")
        return True
    elif "what did i say" in command:
        if conversation_history:
            speak(f"You previously said: {conversation_history[-2]}")
        else:
            speak("I haven't recorded anything yet.")
        return True
    elif "you're smart" in command or "good job" in command:
        speak("Thanks! I try my best to be helpful.")
        return True
    elif "thank you" in command:
        speak("You're always welcome!")
        return True
    elif "bye" in command or "goodbye" in command:
        speak("Goodbye! Call me anytime.")
        return True
    return False
def detect_location():
    try:
        response = requests.get("https://ipinfo.io")
        data = response.json()
        city = data.get("city")
        region = data.get("region")
        country = data.get("country")
        return f"{city}, {region}, {country}"
    except Exception:
        return None
def open_camera_mode():
    speak("Camera is now open.")

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        speak("Webcam could not be accessed.")
        return

    time.sleep(1.5)

    recording = False
    out = None
    command_queue = []

    def listen_in_background():
        while True:
            command = take_command(timeout=3, phrase_time_limit=4)
            if command:
                command_queue.append(command.lower())
            time.sleep(0.5)
    listener_thread = threading.Thread(target=listen_in_background, daemon=True)
    listener_thread.start()

    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        cv2.imshow("Jarvis Camera", frame)
        if command_queue:
            command = command_queue.pop(0)

            if "take picture" in command:
                filename = f"jarvis_picture_{int(time.time())}.jpg"
                cv2.imwrite(filename, frame)
                speak(f"Picture saved as {filename}.")

            elif "record video" in command and not recording:
                speak("Recording started. Say 'stop recording' to stop.")
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                filename = f"jarvis_video_{int(time.time())}.avi"
                out = cv2.VideoWriter(filename, fourcc, 20.0, (640, 480))
                recording = True

            elif "stop recording" in command and recording:
                recording = False
                if out:
                    out.release()
                speak("Recording stopped and saved.")

            elif "close camera" in command or "exit" in command:
                speak("Closing the camera.")
                break

        if recording and out:
            out.write(frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    if out:
        out.release()
    cv2.destroyAllWindows()
def speak(text):
    print(f"🗣 Jarvis says: {text}")
    try:
        engine = pyttsx3.init('sapi5')
        voices = engine.getProperty('voices')
        for voice in voices:
            if "david" in voice.name.lower() or "zira" in voice.name.lower():
                engine.setProperty('voice', voice.id)
                break
        else:
            engine.setProperty('voice', voices[0].id)
        engine.setProperty('rate', 185)
        engine.setProperty('volume', 1.0)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"Speech error: {e}")
def greet_user():
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good morning sir. Jarvis system is online.")
    elif 12 <= hour < 18:
        speak("Good afternoon sir. Jarvis system is online.")
    else:
        speak("Good evening sir. Jarvis system is online.")

def take_command(timeout=5, phrase_time_limit=6):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            query = r.recognize_google(audio, language='en-in')
            print(f"🗣 You said: {query}")
            return query.lower()
        except sr.WaitTimeoutError:
            pass
        except sr.UnknownValueError:
            speak("Input unclear.")
        except sr.RequestError:
            speak("Speech recognition system error.")
        return ""

def open_file_or_folder(command):
    paths = {
        "documents": os.path.expanduser("~/Documents"),
        "downloads": os.path.expanduser("~/Downloads"),
        "desktop": os.path.expanduser("~/Desktop"),
        "pictures": os.path.expanduser("~/Pictures"),
        "music": os.path.expanduser("~/Music"),
    }
    for name, path in paths.items():
        if name in command:
            speak(f"Accessing {name}")
            os.startfile(path)
            return
    if "open" in command:
        filename = command.replace("open", "").strip()
        search_root = os.path.expanduser("~/")
        for root, dirs, files in os.walk(search_root):
            for file in files:
                if filename.lower() in file.lower():
                    file_path = os.path.join(root, file)
                    speak(f"Opening {file}")
                    os.startfile(file_path)
                    return
        speak("File not found.")

def open_application(command):
    app_paths = {
        "brave": r"C:\\Program Files\\Application\\Brave.exe",
        "notepad": "notepad.exe",
        "calculator": "calc.exe",
        "vs code": r"C:\\Users\\letyo\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
        "word": r"C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE",
        "excel": r"C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE",
        "powerpoint": r"C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE",
        "paint": "mspaint.exe",
        "command prompt": "cmd.exe",
    }
    for app, path in app_paths.items():
        if app in command:
            speak(f"Launching {app}")
            try:
                os.startfile(path)
            except Exception:
                speak(f"Failed to open {app}")
            return True
    return False

def close_application(command):
    app_keywords = {
        "brave": "brave.exe",
        "notepad": "notepad.exe",
        "calculator": "calculator.exe",
        "vs code": "code.exe",
        "word": "winword.exe",
        "excel": "excel.exe",
        "powerpoint": "powerpnt.exe",
        "paint": "mspaint.exe",
        "youtube": "brave.exe",
        "command prompt": "cmd.exe"
    }

    for app, process in app_keywords.items():
        if app in command:
            try:
                subprocess.call(["taskkill", "/f", "/im", process], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                speak(f"{app.capitalize()} has been closed.")
                return True
            except Exception:
                speak(f"Unable to close {app}.")
                return True
    return False

def get_weather_forecast(city_name, api_key):
    search_query = f"{city_name}, Tamil Nadu, IN"
    url = "http://api.openweathermap.org/data/2.5/forecast"
    params = {'q': search_query, 'appid': api_key, 'units': 'metric', 'cnt': 24}
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if data.get("cod") != "200":
            speak(f"Unable to retrieve forecast for {city_name}.")
            return
        speak(f"Forecast for {city_name}:")
        for i in range(0, len(data["list"]), 8):
            forecast = data["list"][i]
            date = forecast["dt_txt"].split(" ")[0]
            desc = forecast["weather"][0]["description"]
            temp = forecast["main"]["temp"]
            speak(f"On {date}, {desc}, temperature {temp}°C.")
    except Exception:
        speak("Forecast retrieval error.")

def get_weather(city_name, api_key):
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {'q': city_name, 'appid': api_key, 'units': 'metric'}
    try:
        response = requests.get(base_url, params=params)
        data = response.json()
        if data["cod"] != 200:
            speak(f"City {city_name} not found.")
            return
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        speak(f"{city_name}: {desc}, {temp}°C.")
    except Exception:
        speak("Weather data error.")
def laptop_description():
    try:
        system = platform.system()
        release = platform.release()
        version = platform.version()
        processor = platform.processor()
        architecture = platform.architecture()[0]
        ram = round(psutil.virtual_memory().total / (1024 ** 3), 2)
        battery = psutil.sensors_battery()
        battery_status = f"Battery at {battery.percent}%" if battery else "Battery info not available."

        gpus = GPUtil.getGPUs()
        gpu_info = gpus[0].name if gpus else "GPU info not available."

        description = f"Operating System: {system} {release} ({version}). Processor: {processor}. Architecture: {architecture}. RAM: {ram} GB. {battery_status}. Graphics: {gpu_info}."
        speak(description)
    except Exception as e:
        speak("Unable to retrieve laptop description.")
def process_command(command):
    if 'time' in command:
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"Time: {current_time}")
    if mini_chatbot(command):
        return
    elif 'open youtube' in command:
        speak("Launching YouTube")
        webbrowser.open("https://www.youtube.com")
    elif 'play' in command and 'song' in command or 'on youtube' in command:
        try:
            song = command.replace("play", "").replace("on youtube", "").replace("song", "").strip()
            speak(f"Searching YouTube for {song}")
            query = urllib.parse.quote_plus(song)
            webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        except Exception:
            speak("Unable to search the song on YouTube.")
    elif 'camera' in command or 'take picture' in command or 'record video' in command:
        open_camera_mode()

    elif 'take picture' in command or 'capture image' in command:
        take_picture()

    elif 'take video' in command or 'record video' in command:
        take_video()

    elif 'open wikipedia' in command:
        speak("Launching Wikipedia")
        webbrowser.open("https://www.wikipedia.org")

    elif 'weather in' in command or "what's the weather" in command:
        city = command.split("in")[-1].strip() if "in" in command else "your city"
        get_weather(city, OPENWEATHER_API_KEY)

    elif 'forecast' in command:
        city = command.split("in")[-1].strip() if "in" in command else "your city"
        get_weather_forecast(city, OPENWEATHER_API_KEY)

    elif 'laptop description' in command or 'system information' in command:
        laptop_description()

    elif 'close' in command:
        if not close_application(command):
            speak("Couldn't find matching app to close.")

    elif any(kw in command for kw in ['what is', 'who is', 'define', 'tell me about']):
        try:
            topic = command.replace("what is", "").replace("who is", "").replace("define", "").replace("tell me about", "").strip()
            speak(f"Searching {topic}.")
            result = wikipedia.summary(topic, sentences=2)
            speak(result)
        except Exception:
            speak("Unable to retrieve Wikipedia result. Redirecting to browser.")
            query = urllib.parse.quote_plus(command)
            webbrowser.open(f"https://www.google.com/search?q={query}")

    elif 'open' in command or 'file' in command or 'folder' in command:
        if not open_application(command):
            open_file_or_folder(command)

    elif 'stop' in command or 'exit' in command or 'quit' in command:
        speak("System shutdown.")
        sys.exit()

    else:
        speak("Command not recognized.")

def main():
    speak("Initializing systems.")
    time.sleep(1)
    greet_user()
    wake_words = ["jarvis", "hey jarvis", "okay jarvis", "hello jarvis"]
    attempts = 0
    max_attempts = 5
    while True:
        if attempts >= max_attempts:
            speak("No valid wake word. Terminating session.")
            sys.exit()

        speak("Awaiting wake word.")
        query = take_command()

        if any(wake in query for wake in wake_words):
            speak("Command mode activated.")
            speak("How can I help you boss?...")
            break
        elif query.strip() != "":
            speak("Invalid trigger.")
            attempts += 1
        else:
            speak("No input received.")
            attempts += 1

    paused = False
    last_command = None

    while True:
        command = take_command()
        if not command:
            continue
        if any(word in command for word in ["exit", "stop", "shutdown","terminate"]):
            speak("System shutdown.")
            break
        if not paused and any(word in command for word in ["wait", "pause", "hold on"]):
            paused = True
            last_command = command
            speak("Paused. Say 'resume' to continue.")
            while paused:
                resume_cmd = take_command()
                if not resume_cmd:
                    continue
                if any(word in resume_cmd for word in ["resume","continue","ready"]):
                    speak("Resuming operations.")
                    paused = False
                    if last_command:
                        process_command(last_command)
                        last_command = None
                else:
                    speak("Still in pause mode. Say 'resume' to continue.")
            continue

        last_command = command
        process_command(command)

if __name__ == "__main__":
    main()