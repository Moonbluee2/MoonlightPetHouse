from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils.timezone import now
from django.db.models import Q, Sum
from django.db.models.functions import ExtractMonth, TruncMonth
from django.utils import timezone

from .forms import MascotaForm, CustomUserCreationForm, CustomLoginForm, PagoForm, PerfilForm, EstanciaForm
from .models import Mascota, Pago, Perfil, Gasto, CategoriaGasto, CajaChica, PresupuestoCategoria, Estancia, Turno
from calendar import monthrange
from collections import OrderedDict
from datetime import datetime
from django.contrib.auth.models import User

import uuid
import openpyxl
import calendar
from reportlab.pdfgen import canvas

# DASHBOARD
@login_required
def dashboard(request):
    form = EstanciaForm()

    if request.method == 'POST':
        mascota_nombre = request.POST.get('mascota')
        fecha_inicio = request.POST.get('fecha_inicio')
        fecha_fin = request.POST.get('fecha_fin')
        turno_nombre = request.POST.get('turno')

        # Buscar la mascota por nombre exacto
        try:
            mascota = Mascota.objects.get(nombre=mascota_nombre)
        except Mascota.DoesNotExist:
            mascota = None

        # Buscar el turno por nombre exacto
        try:
            turno = Turno.objects.get(nombre=turno_nombre)
        except Turno.DoesNotExist:
            turno = None

        if mascota and turno:
            estancia = Estancia.objects.create(
                mascota=mascota,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                turno=turno
            )
            estancia.save()
            return redirect('dashboard')  # recarga limpia

    # 🗓️ Mostrar datos del mes actual
    mes_str = request.GET.get('mes')
    if mes_str:
        fecha_inicio = datetime.strptime(mes_str, '%Y-%m')
    else:
        fecha_inicio = datetime.now()

    mes_actual = fecha_inicio.replace(day=1)
    siguiente_mes = (
        mes_actual.replace(year=mes_actual.year + 1, month=1)
        if mes_actual.month == 12 else
        mes_actual.replace(month=mes_actual.month + 1)
    )

    mascotas_mes = Mascota.objects.filter(
        fecha_ingreso__gte=mes_actual,
        fecha_ingreso__lt=siguiente_mes
    ).order_by('fecha_ingreso')

    todas_mascotas = Mascota.objects.all().order_by('nombre')
    estancias = Estancia.objects.select_related('mascota', 'turno').all().order_by('-fecha_inicio')

    context = {
        'user': request.user,
        'form': form,
        'mes_actual': mes_actual,
        'mascotas_mes': mascotas_mes,
        'todas_mascotas': todas_mascotas,
        'turno_actual': 'dia',
        'encargado_turno': 'María',
        'ingresos_mes': 4500,
        'grupo_gatos': Mascota.objects.filter(tipo='gato'),
        'grupo_perros': Mascota.objects.filter(tipo='perro'),
        'estancias': estancias,
    }

    return render(request, 'sistema/dashboard.html', context)

# PERFIL DE USUARIO
@login_required
def perfil_usuario(request):
    perfil = get_object_or_404(Perfil, usuario=request.user)
    return render(request, 'sistema/perfil.html', {'perfil': perfil})

# REGISTRAR ESTANCIA
@login_required
def registrar_estancia(request):
    if request.method == 'POST':
        form = EstanciaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = EstanciaForm()
    
    return render(request, 'sistema/estancia_form.html', {'form': form})

# LISTAR ESTANCIAS
@login_required
def lista_estancias(request):
    estancias = Estancia.objects.all().order_by('-fecha_inicio')
    return render(request, 'sistema/lista_estancias.html', {'estancias': estancias})

# REPORTES INTERNOS
@login_required
def reportes_internos(request):
    pagos_por_mes = (
        Pago.objects
        .annotate(mes=TruncMonth('fecha'))
        .values('mes')
        .annotate(total=Sum('monto'))
        .order_by('mes')
    )

    # Convertir fechas a nombres de mes y organizar en OrderedDict
    pagos_mensuales = OrderedDict()
    for pago in pagos_por_mes:
        nombre_mes = calendar.month_name[pago['mes'].month]
        pagos_mensuales[nombre_mes] = round(pago['total'], 2)

    return render(request, 'sistema/reportes.html', {'pagos_mensuales': pagos_mensuales})

# REGISTRAR USUARIO
def register_user(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario creado exitosamente. Ya puedes iniciar sesión.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'sistema/register.html', {'form': form})

    

# LOGIN
def login_view(request):
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Usuario no encontrado. Por favor crea una cuenta.')
            return redirect('login')
    else:
        form = CustomLoginForm()
    return render(request, 'sistema/login.html', {'form': form})

# LOGOUT
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# SOLO ADMIN
@login_required
def solo_admin(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("No tienes permiso para ver esta página.")
    return render(request, 'sistema/solo_admin.html')

# REPORTE DE TURNO
# @login_required
# def reporte_turno(request):
#     ahora = timezone.now()
#     turno_actual = 'dia' if 6 <= ahora.hour < 18 else 'noche'

#     turno_obj = Turno.objects.filter(tipo=turno_actual).first()
#     encargado_turno = request.user.get_full_name()
# 
#     mascotas_turno = Mascota.objects.filter(turno=turno_obj)
#     pagos_turno = Pago.objects.filter(fecha_pago__date=ahora.date())  # usando 'fecha_pago'
#     total_turno = pagos_turno.aggregate(Sum('cantidad'))['cantidad__sum'] or 0
# 
#     return render(request, 'sistema/reporte_turno.html', {
#         'turno_actual': turno_actual,
#         'encargado_turno': encargado_turno,
#         'mascotas_turno': mascotas_turno,
#         'pagos_turno': pagos_turno,
#         'total_turno': total_turno,
#         'ahora': ahora,
#     })

# DASHBOARD
@login_required
def dashboard(request):
    hoy = now().date()
    inicio_mes = hoy.replace(day=1)

    mascotas_mes = Mascota.objects.filter(fecha_ingreso__gte=inicio_mes)

    return render(request, 'sistema/dashboard.html', {
        'mascotas_mes': mascotas_mes,
    })

# REPORTE MENSUAL
@login_required
def reporte_mensual(request):
    pagos = (
        Pago.objects
        .annotate(mes=TruncMonth('fecha_pago'))
        .values('mes')
        .annotate(total=Sum('cantidad'))
        .order_by('mes')
    )

    pagos_mensuales = {}
    meses = []
    totales = []

    for pago in pagos:
        mes_num = pago['mes'].month
        mes_nombre = calendar.month_name[mes_num]
        total = float(pago['total'])
        pagos_mensuales[mes_nombre] = total
        meses.append(mes_nombre)
        totales.append(total)

    context = {
        'pagos_mensuales': pagos_mensuales,
        'meses': meses,
        'totales': totales,
    }
    return render(request, 'sistema/reporte_mensual.html', context)

# GASTOS POR CATEGORÍA
@login_required
def gastos_categoria(request):
    categorias = CategoriaGasto.objects.all()
    gastos = {}
    for cat in categorias:
        total = Gasto.objects.filter(categoria=cat).aggregate(Sum('monto'))['monto__sum'] or 0
        gastos[cat.nombre] = total
    return render(request, 'sistema/gastos_categoria.html', {'gastos': gastos})

# CAJA CHICA
@login_required
def caja_chica(request):
    caja = CajaChica.objects.first()
    if not caja:
        # Si no hay caja registrada aún, crea una con presupuesto inicial
        caja = CajaChica.objects.create(presupuesto_mensual=0.00, gastos_total=0.00)
    
    restante = caja.presupuesto_mensual - caja.gastos_total
    return render(request, 'sistema/caja_chica.html', {
        'presupuesto_caja': caja.presupuesto_mensual,
        'gastos_caja': caja.gastos_total,
        'restante': restante
    })

# ALERTAS DE PRESUPUESTO
@login_required
def alertas_presupuesto(request):
    alertas = []
    presupuestos = PresupuestoCategoria.objects.all()
    for p in presupuestos:
        gasto_total = Gasto.objects.filter(categoria=p.categoria).aggregate(Sum('monto'))['monto__sum'] or 0
        if gasto_total > p.monto_maximo:
            alertas.append(f"⚠️ Has excedido el presupuesto en {p.categoria.nombre}")
    return render(request, 'sistema/alertas_presupuesto.html', {'alertas': alertas})

# EDITAR PERFIL
@login_required
def editar_perfil(request):
    perfil, created = Perfil.objects.get_or_create(usuario=request.user)

    if request.method == 'POST':
        form = PerfilForm(request.POST, instance=perfil)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = PerfilForm(instance=perfil)

    return render(request, 'sistema/editar_perfil.html', {'form': form})

from django import forms
from .models import Perfil
class MiFormulario(forms.Form):
    perfil = forms.ModelChoiceField(queryset=Perfil.objects.all())

# REGISTRAR MASCOTA
@login_required
def registrar_mascota(request):
    if request.method == 'POST':
        form = MascotaForm(request.POST)
        if form.is_valid():
            mascota = form.save(commit=False)
            mascota.save()
            messages.success(request, 'Mascota registrada con éxito')
            return redirect('dashboard')
    else:
        form = MascotaForm()
    return render(request, 'sistema/registrar_mascota.html', {'form': form})

# LISTAR MASCOTAS
@login_required
def listar_mascotas(request):
    mascotas = Mascota.objects.all()
    return render(request, 'sistema/listar_mascotas.html', {'mascotas': mascotas})

# LISTA DE MASCOTAS CON PAGINACIÓN Y BUSCADOR
@login_required
def lista_mascotas(request):
    query = request.GET.get('q')
    mascotas = Mascota.objects.all()

    if query:
        mascotas = mascotas.filter(
            Q(nombre__icontains=query) | Q(raza__icontains=query)
        )

    paginator = Paginator(mascotas, 10)
    page_number = request.GET.get('page')
    mascotas_page = paginator.get_page(page_number)

    return render(request, 'sistema/lista_mascotas.html', {
        'mascotas': mascotas_page,
        'query': query
    })

# REGISTRAR PAGO
@login_required
def registrar_pago(request):
    if request.method == 'POST':
        form = PagoForm(request.POST)
        if form.is_valid():
            pago = form.save()
            return redirect('recibo_pago', pago_id=pago.id)
    else:
        form = PagoForm()
    return render(request, 'sistema/registrar_pago.html', {'form': form})

# MOSTRAR RECIBO
@login_required
def recibo_pago(request, pago_id):
    pago = get_object_or_404(Pago, id=pago_id)
    return render(request, 'sistema/recibo.html', {'pago': pago})

# IMPRIMIR RECIBO CON DATOS FIJOS (opcional)
@login_required
def imprimir_recibo(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id)
    folio = str(uuid.uuid4())[:8].upper()
    fecha = now()
    servicio = "Consulta General"
    precio = 250.00

    return render(request, 'sistema/recibo.html', {
        'folio': folio,
        'fecha': fecha,
        'mascota': mascota.nombre,
        'dueno': mascota.perfil.usuario.get_full_name() if mascota.perfil else "No asignado",
        'servicio': servicio,
        'precio': precio,
    })

# EXPORTAR PDF HISTORIAL
@login_required
def exportar_pdf_historial(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id)
    pagos = Pago.objects.filter(mascota=mascota)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="historial_{mascota.nombre}.pdf"'

    p = canvas.Canvas(response)
    p.drawString(100, 800, f"Historial de Pagos - {mascota.nombre}")

    y = 770
    for pago in pagos:
        p.drawString(100, y, f"{pago.fecha_pago.strftime('%d/%m/%Y')} - {pago.tipo_pago} - ${pago.cantidad} - {pago.metodo_pago}")
        y -= 20
        if y < 50:
            p.showPage()
            y = 800

    p.showPage()
    p.save()
    return response

# EXPORTAR EXCEL HISTORIAL
@login_required
def exportar_excel_historial(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id)
    pagos = Pago.objects.filter(mascota=mascota)

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = f"Pagos {mascota.nombre}"

    sheet.append(['Fecha de Pago', 'Tipo', 'Cantidad', 'Método'])
    for pago in pagos:
        sheet.append([pago.fecha_pago.strftime('%Y-%m-%d'), pago.tipo_pago, float(pago.cantidad), pago.metodo_pago])

    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = f'attachment; filename="historial_{mascota.nombre}.xlsx"'
    workbook.save(response)
    return response

# HISTORIAL DE PAGOS
@login_required
def historial_pagos(request, mascota_id):
    mascota = get_object_or_404(Mascota, pk=mascota_id)
    pagos = Pago.objects.filter(mascota=mascota).order_by('-fecha_pago')
    return render(request, 'sistema/historial_pagos.html', {'mascota': mascota, 'pagos': pagos})

# EDITAR MASCOTA
@login_required
def editar_mascota(request, mascota_id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("No tienes permiso para editar.")

    mascota = get_object_or_404(Mascota, id=mascota_id)
    if request.method == 'POST':
        form = MascotaForm(request.POST, request.FILES, instance=mascota)
        if form.is_valid():
            form.save()
            messages.success(request, 'Mascota actualizada correctamente.')
            return redirect('lista_mascotas')
    else:
        form = MascotaForm(instance=mascota)
    return render(request, 'sistema/editar_mascota.html', {'form': form, 'mascota': mascota})

# ELIMINAR MASCOTA
@login_required
def eliminar_mascota(request, mascota_id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("No tienes permiso para eliminar.")

    mascota = get_object_or_404(Mascota, id=mascota_id)
    if request.method == 'POST':
        mascota.delete()
        messages.success(request, 'Mascota eliminada correctamente.')
        return redirect('lista_mascotas')
    return render(request, 'sistema/confirmar_eliminar.html', {'mascota': mascota})
