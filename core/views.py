from django.contrib import messages
from django.shortcuts import redirect, render
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
import plotly.express as px
import plotly.io as pio
from core.models import DeepfakeDataset
from .forms import LoginForm, ProfileUpdateForm, RegisterForm
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

def base_view(request):

    return render(request, "base.html")

def register(request):

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            full_name = form.cleaned_data['full_name']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists. Please login.")
                return render(request, 'register.html', {'form': form})

            User.objects.create_user(
                username=email,
                email=email,
                password=password,      
                first_name=full_name
            )

            messages.success(request, "Account created successfully.")
            return redirect('login')

    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):

    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            user = authenticate(request, username=email, password=password)

            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                form.add_error(None, "Invalid email or password")

    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('base')

def dataset_explorer(request):
    df = pd.read_csv('core/data/dataset.csv')

    data = df.to_dict(orient='records')

    paginator = Paginator(data, 100) 

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'dataset.html', {
        'page_obj': page_obj
    })

def dashboard(request):

    data = DeepfakeDataset.objects.all()

    search = request.GET.get('search')
    if search:
        data = data.filter(label__icontains=search)

    sort = request.GET.get('sort')
    if sort:
        data = data.order_by(sort)

    paginator = Paginator(data, 100)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'dashboard.html', {
        'page_obj': page_obj
    })

@login_required
def profile_view(request):
    user = request.user 

    return render(request, 'profile.html', {
        'user': user
    })

@login_required
def update_profile(request):
    profile = request.user.profile

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile)

    return render(request, 'update_profile.html', {
        'form': form
    })

from django.shortcuts import render
from .models import DeepfakeDataset
import plotly.express as px
import plotly.io as pio


def graphs_view(request):

    data = DeepfakeDataset.objects.all()

    labels = []
    counts = []

    for item in data.values('label').distinct():
        label = item['label']
        labels.append(label)
        counts.append(data.filter(label=label).count())

    fig1 = px.bar(
        x=labels,
        y=counts,
        title="Real vs Fake Distribution",
        labels={'x': 'Label', 'y': 'Count'}
    )

    real_fake_graph = pio.to_html(fig1, full_html=False)

    age_labels = []
    age_counts = []

    for item in data.values('age_group').distinct():
        age = item['age_group']
        age_labels.append(age)
        age_counts.append(data.filter(age_group=age).count())

    fig2 = px.pie(
        names=age_labels,
        values=age_counts,
        title="Age Group Distribution"
    )

    age_graph = pio.to_html(fig2, full_html=False)

    gender_labels = []
    gender_counts = []

    for item in data.values('gender').distinct():
        gender = item['gender']
        gender_labels.append(gender)
        gender_counts.append(data.filter(gender=gender).count())

    fig3 = px.bar(
        x=gender_labels,
        y=gender_counts,
        title="Gender Distribution",
        labels={'x': 'Gender', 'y': 'Count'}
    )

    gender_graph = pio.to_html(fig3, full_html=False)

    method_labels = []
    method_counts = []

    for item in data.values('fake_method').distinct():
        method = item['fake_method']
        method_labels.append(method)
        method_counts.append(data.filter(fake_method=method).count())

    fig4 = px.bar(
        x=method_labels,
        y=method_counts,
        title="Fake Method Distribution",
        labels={'x': 'Method', 'y': 'Count'}
    )

    method_graph = pio.to_html(fig4, full_html=False)

    return render(
        request,
        'graphs.html',
        {
            'real_fake_graph': real_fake_graph,
            'age_graph': age_graph,
            'gender_graph': gender_graph,
            'method_graph': method_graph,
            'total_records': data.count()
        }
    )

@login_required
def reports_view(request):
    return render(request, 'reports.html')

def download_report(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="deepfake_report.pdf"'

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()

    elements = []
    
    title = Paragraph("Deepfake Analytics System - Dataset Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    
    qs = DeepfakeDataset.objects.all()

    total = qs.count()
    real = qs.filter(label__iexact="real").count()
    fake = qs.filter(label__iexact="fake").count()

    elements.append(Paragraph(f"Total Records: {total}", styles['Normal']))
    elements.append(Paragraph(f"Real Images: {real}", styles['Normal']))
    elements.append(Paragraph(f"Fake Images: {fake}", styles['Normal']))
    elements.append(Spacer(1, 15))


    elements.append(Paragraph("Category Breakdown:", styles['Heading2']))

    categories = qs.values_list('category', flat=True).distinct()

    for c in categories:
        if c:
            count = qs.filter(category=c).count()
            elements.append(Paragraph(f"{c}: {count}", styles['Normal']))

    elements.append(Spacer(1, 15))


    elements.append(Paragraph("Gender Distribution:", styles['Heading2']))

    male = qs.filter(gender__iexact="male").count()
    female = qs.filter(gender__iexact="female").count()

    elements.append(Paragraph(f"Male: {male}", styles['Normal']))
    elements.append(Paragraph(f"Female: {female}", styles['Normal']))


    other_genders = qs.values_list('gender', flat=True).distinct()

    for g in other_genders:
        if g and g.lower() not in ["male", "female"]:
            count = qs.filter(gender=g).count()
            elements.append(Paragraph(f"{g}: {count}", styles['Normal']))

    elements.append(Spacer(1, 15))


    elements.append(Paragraph("Fake Methods Used:", styles['Heading2']))

    methods = qs.values_list('fake_method', flat=True).distinct()

    for m in methods:
        if m:
            count = qs.filter(fake_method=m).count()
            elements.append(Paragraph(f"{m}: {count}", styles['Normal']))

    elements.append(Spacer(1, 15))

    
    elements.append(Paragraph("Age Group Distribution:", styles['Heading2']))

    ages = qs.values_list('age_group', flat=True).distinct()

    for a in ages:
        if a:
            count = qs.filter(age_group=a).count()
            elements.append(Paragraph(f"{a}: {count}", styles['Normal']))


    doc.build(elements)

    return response