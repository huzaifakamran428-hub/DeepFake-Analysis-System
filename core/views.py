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

            username = email

            User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=full_name    
            )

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

def graphs_view(request):

    data = DeepfakeDataset.objects.all()

    real_fake = data.values('label')
    real_count = data.filter(label="real").count()
    fake_count = data.filter(label="fake").count()

    fig1 = px.bar(
        x=["Real", "Fake"],
        y=[real_count, fake_count],
        title="Real vs Fake Distribution"
    )

    real_fake_graph = pio.to_html(fig1, full_html=False)

    age_data = data.values('age_group')

    age_labels = []
    age_counts = []

    for a in set([x['age_group'] for x in age_data]):
        age_labels.append(a)
        age_counts.append(data.filter(age_group=a).count())

    fig2 = px.pie(
        names=age_labels,
        values=age_counts,
        title="Age Distribution"
    )

    age_graph = pio.to_html(fig2, full_html=False)

    genders = ["male", "female"]
    gender_counts = [
        data.filter(gender="male").count(),
        data.filter(gender="female").count()
    ]

    fig3 = px.bar(
        x=genders,
        y=gender_counts,
        title="Gender Distribution"
    )

    gender_graph = pio.to_html(fig3, full_html=False)

    methods = data.values('fake_method')

    method_labels = []
    method_counts = []

    for m in set([x['fake_method'] for x in methods]):
        method_labels.append(m)
        method_counts.append(data.filter(fake_method=m).count())

    fig4 = px.bar(
        x=method_labels,
        y=method_counts,
        title="Fake Detection Methods Comparison"
    )

    method_graph = pio.to_html(fig4, full_html=False)

    return render(request, 'graphs.html', {
        "real_fake_graph": real_fake_graph,
        "age_graph": age_graph,
        "gender_graph": gender_graph,
        "method_graph": method_graph
    })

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

    total = DeepfakeDataset.objects.count()
    real = DeepfakeDataset.objects.filter(label="real").count()
    fake = DeepfakeDataset.objects.filter(label="fake").count()

    elements.append(Paragraph(f"Total Records: {total}", styles['Normal']))
    elements.append(Paragraph(f"Real Images: {real}", styles['Normal']))
    elements.append(Paragraph(f"Fake Images: {fake}", styles['Normal']))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph("Category Breakdown:", styles['Heading2']))

    categories = DeepfakeDataset.objects.values_list('category', flat=True).distinct()

    for c in categories:
        count = DeepfakeDataset.objects.filter(category=c).count()
        elements.append(Paragraph(f"{c}: {count}", styles['Normal']))

    elements.append(Spacer(1, 15))

    male = DeepfakeDataset.objects.filter(gender="male").count()
    female = DeepfakeDataset.objects.filter(gender="female").count()

    elements.append(Paragraph("Gender Distribution:", styles['Heading2']))
    elements.append(Paragraph(f"Male: {male}", styles['Normal']))
    elements.append(Paragraph(f"Female: {female}", styles['Normal']))

    elements.append(Spacer(1, 15))

    elements.append(Paragraph("Fake Methods Used:", styles['Heading2']))

    methods = DeepfakeDataset.objects.values_list('fake_method', flat=True).distinct()

    for m in methods:
        count = DeepfakeDataset.objects.filter(fake_method=m).count()
        elements.append(Paragraph(f"{m}: {count}", styles['Normal']))

    doc.build(elements)

    return response