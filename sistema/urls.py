from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('registrar/', views.registrar_mascota, name='registrar_mascota'),
    path('login/', auth_views.LoginView.as_view(template_name='sistema/login.html',redirect_authenticated_user=True,next_page='dashboard'), name='login'),
    path('editar-perfil/', views.editar_perfil, name='editar_perfil'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('reporte-mensual/', views.reporte_mensual, name='reporte_mensual'),
    path('register/', views.register_user, name='register'),
    path('mascotas/', views.lista_mascotas, name='lista_mascotas'),
    path('mascotas/editar/<int:mascota_id>/', views.editar_mascota, name='editar_mascota'),
    path('mascotas/eliminar/<int:mascota_id>/', views.eliminar_mascota, name='eliminar_mascota'),
    path('registrar-pago/', views.registrar_pago, name='registrar_pago'),
    path('recibo/pago/<int:pago_id>/', views.recibo_pago, name='recibo_pago'),
    path('recibo/mascota/<int:mascota_id>/', views.imprimir_recibo, name='imprimir_recibo'),
    path('historial/pdf/<int:mascota_id>/', views.exportar_pdf_historial, name='exportar_pdf_historial'),
    path('historial/excel/<int:mascota_id>/', views.exportar_excel_historial, name='exportar_excel_historial'),
    path('historial/<int:mascota_id>/', views.historial_pagos, name='historial_pagos'),
    path('gastos_categoria/', views.gastos_categoria, name='gastos_categoria'),
    path('caja_chica/', views.caja_chica, name='caja_chica'),
    path('alertas_presupuesto/', views.alertas_presupuesto, name='alertas_presupuesto'),
    path('estancia/registrar/', views.registrar_estancia, name='registrar_estancia'),
    path('registrar-estancia/', views.registrar_estancia, name='registrar_estancia'),
    path('lista-estancias/', views.lista_estancias, name='lista_estancias'),
    path('reportes/', views.reportes_internos, name='reportes_internos'),
    path('perfil/', views.perfil_usuario, name='perfil_usuario'),
]
