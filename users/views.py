import os
import re
import zlib
import bcrypt
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
import google.generativeai as genai
from dotenv import load_dotenv

from .models import UserRegistrationModel
from .forms import UserRegistrationForm

# Load .env variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in environment variables. Please set it in your .env file")
genai.configure(api_key=api_key)


# ─── Registration ───────────────────────────────────────────

def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Registration successful! You can now sign in.')
            return redirect('UserLoginCheck')
        else:
            # Show specific field errors
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, error)
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistration.html', {'form': form})


# ─── Login ──────────────────────────────────────────────────

def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid', '').strip()
        pswd = request.POST.get('password', '').strip()

        if not loginid or not pswd:
            messages.error(request, 'Please enter both Login ID and Password.')
            return render(request, 'UserLogin.html')

        try:
            user = UserRegistrationModel.objects.get(loginid=loginid)

            # Verify bcrypt hashed password
            if bcrypt.checkpw(pswd.encode('utf-8'), user.password.encode('utf-8')):
                if user.status == "activated":
                    request.session['id'] = user.id
                    request.session['loggeduser'] = user.name
                    request.session['loginemail'] = user.email
                    return redirect('UserHome')
                elif user.status == 'deactivated':
                    messages.error(request, '🚫 Your account has been deactivated. Please contact admin.')
                else:
                    messages.error(request, '⏳ Your account is pending activation. Please wait.')
            else:
                messages.error(request, '❌ Incorrect password. Please try again.')

        except UserRegistrationModel.DoesNotExist:
            messages.error(request, '❌ No account found with this Login ID. Please register first.')

    return render(request, 'UserLogin.html')


# ─── Dashboard ──────────────────────────────────────────────

def UserHome(request):
    if 'loggeduser' not in request.session:
        messages.error(request, 'Please login first.')
        return redirect('UserLoginCheck')
    return render(request, 'users/UserHome.html')


# ─── PlantUML Encoding ─────────────────────────────────────

def plantuml_encode(text):
    deflate = zlib.compressobj(level=9, method=zlib.DEFLATED, wbits=-15)
    compressed = deflate.compress(text.encode('utf-8')) + deflate.flush()
    return encode_plantuml_base64(compressed)


def encode_plantuml_base64(data):
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
    result = ""
    i = 0
    while i < len(data):
        b1 = data[i]
        b2 = data[i+1] if i+1 < len(data) else 0
        b3 = data[i+2] if i+2 < len(data) else 0
        i += 3

        c1 = b1 >> 2
        c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
        c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
        c4 = b3 & 0x3F

        result += alphabet[c1 & 0x3F] + alphabet[c2 & 0x3F] + alphabet[c3 & 0x3F] + alphabet[c4 & 0x3F]
    return result


# ─── AI Generation ──────────────────────────────────────────

def generate_diagram_code(prompt):
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        system_prompt = (
            "You are a PlantUML diagram generator.\n"
            "Return ONLY PlantUML code enclosed with @startuml and @enduml.\n"
            "No markdown, no extra formatting.\n"
            f"{prompt}"
        )
        response = model.generate_content(system_prompt)
        text = response.text.strip()

        # Strip markdown code blocks if present
        if text.startswith("```"):
            text = re.sub(r'^```(?:plantuml)?\s*\n', '', text)
            text = re.sub(r'\n```\s*$', '', text)
            text = text.strip()

        if not (text.startswith("@startuml") and text.endswith("@enduml")):
            return None, "⚠️ Invalid format: Missing @startuml or @enduml"

        return text, None
    except Exception as e:
        return None, f"❌ AI Error: {str(e)}"


def generate_code_from_diagram(prompt):
    """Takes a PlantUML diagram or diagram description and generates source code."""
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        system_prompt = (
            "You are a code generator that reads UML diagrams or PlantUML code.\n"
            "Given the following PlantUML diagram code or diagram description, "
            "generate well-structured source code (Python by default unless specified) "
            "that implements the classes, relationships, and logic shown in the diagram.\n"
            "Return ONLY the source code with proper comments. No markdown formatting.\n"
            "Include docstrings, type hints, and follow best practices.\n\n"
            f"{prompt}"
        )
        response = model.generate_content(system_prompt)
        text = response.text.strip()

        # Strip markdown code blocks if present
        if text.startswith("```"):
            text = re.sub(r'^```(?:python|java|javascript|cpp|c|csharp|go|ruby|php)?\s*\n', '', text)
            text = re.sub(r'\n```\s*$', '', text)
            text = text.strip()

        if not text:
            return None, "⚠️ No code was generated. Please provide a valid diagram."

        return text, None
    except Exception as e:
        return None, f"❌ AI Error: {str(e)}"


# ─── Code → Diagram View ───────────────────────────────────

def code_to_diagram_view(request):
    if 'loggeduser' not in request.session:
        messages.error(request, 'Please login first.')
        return redirect('UserLoginCheck')

    ai_response = ""
    diagram_url = ""
    plantuml_code_output = ""
    uploaded_code_filename = None

    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        uploaded_file = request.FILES.get('code_file')

        try:
            prompt = query
            if uploaded_file:
                fs = FileSystemStorage()
                filename = fs.save(uploaded_file.name, uploaded_file)
                uploaded_code_filename = fs.url(filename)
                with open(fs.path(filename), 'r', encoding='utf-8') as f:
                    file_text = f.read()
                    prompt += "\n" + file_text

            plantuml_code, error = generate_diagram_code(prompt)

            if plantuml_code:
                plantuml_code_output = plantuml_code
                encoded = plantuml_encode(plantuml_code)
                diagram_url = f"https://www.plantuml.com/plantuml/png/{encoded}"
            else:
                ai_response = error

        except Exception as e:
            ai_response = f"❌ Error: {str(e)}"

    return render(request, 'users/generate.html', {
        'ai_response': ai_response,
        'diagram_url': diagram_url,
        'plantuml_code': plantuml_code_output,
        'uploaded_code_filename': uploaded_code_filename,
    })


# ─── Diagram → Code View ───────────────────────────────────

def diagram_to_code_view(request):
    """View for Code as Diagrams — converts PlantUML/diagram to source code."""
    if 'loggeduser' not in request.session:
        messages.error(request, 'Please login first.')
        return redirect('UserLoginCheck')

    ai_response = ""
    generated_code = ""
    uploaded_filename = None

    if request.method == 'POST':
        diagram_input = request.POST.get('diagram_input', '').strip()
        uploaded_file = request.FILES.get('diagram_file')

        try:
            prompt = diagram_input
            if uploaded_file:
                fs = FileSystemStorage()
                filename = fs.save(uploaded_file.name, uploaded_file)
                uploaded_filename = fs.url(filename)
                with open(fs.path(filename), 'r', encoding='utf-8') as f:
                    file_text = f.read()
                    prompt += "\n" + file_text

            code, error = generate_code_from_diagram(prompt)

            if code:
                generated_code = code
            else:
                ai_response = error

        except Exception as e:
            ai_response = f"❌ Error: {str(e)}"

    return render(request, 'users/diagram_to_code.html', {
        'ai_response': ai_response,
        'generated_code': generated_code,
        'uploaded_filename': uploaded_filename,
    })
