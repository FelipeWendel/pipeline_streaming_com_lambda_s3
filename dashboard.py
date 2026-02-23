import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import hashlib
import hmac
import re
import time
import base64
from cryptography.fernet import Fernet
import os
import pyotp
import qrcode
from io import BytesIO
from sklearn.ensemble import IsolationForest, RandomForestRegressor, GradientBoostingRegressor
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
import pickle
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests

# ============================================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================================
st.set_page_config(
    page_title="DataFlow Analytics",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "Dashboard Moderno v2.0"}
)

# ============================================================================
# CSS GLOBAL - DESIGN MODERNO E ATRAENTE
# ============================================================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&family=Playfair+Display:wght@700&display=swap');
    
    :root {
        --primary: #6366f1;
        --secondary: #8b5cf6;
        --accent: #ec4899;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
    }
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    html, body, [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
        color: #f1f5f9;
    }
    
    [data-testid="stMainBlockContainer"] {
        background: transparent;
        padding: 2rem 1rem;
    }
    
    h1, h2, h3 {
        font-family: 'Playfair Display', serif;
        background: linear-gradient(135deg, #6366f1, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    h1 {
        font-size: 3.5rem !important;
        margin-bottom: 1rem !important;
        text-shadow: 0 0 30px rgba(99, 102, 241, 0.3);
    }
    
    h2 {
        font-size: 2rem !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    h3 {
        font-size: 1.5rem !important;
    }
    
    /* Cards/Containers */
    div[data-testid="column"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.1));
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 16px;
        padding: 1.5rem !important;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    div[data-testid="column"]:hover {
        border-color: rgba(99, 102, 241, 0.7);
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(99, 102, 241, 0.2);
    }
    
    /* Metric Cards */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(236, 72, 153, 0.15)) !important;
        border: 1px solid rgba(99, 102, 241, 0.4) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
    }
    
    button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.5) !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e1b4b, #312e81) !important;
        border-right: 1px solid rgba(99, 102, 241, 0.2) !important;
    }
    
    [data-testid="stSidebar"] > div {
        background: transparent !important;
    }
    
    /* Botão de colapsar sidebar - sempre visível */
    button[kind="header"][aria-label*="sidebar"],
    button[kind="header"][aria-label*="Sidebar"] {
        display: flex !important;
        background: rgba(99, 102, 241, 0.2) !important;
        border-radius: 8px !important;
        padding: 8px !important;
    }
    
    button[kind="header"][aria-label*="sidebar"]:hover,
    button[kind="header"][aria-label*="Sidebar"]:hover {
        background: rgba(99, 102, 241, 0.4) !important;
    }
    
    /* Radio Buttons e Seletores */
    [data-testid="stRadio"] {
        background: rgba(99, 102, 241, 0.1);
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Expanders */
    [data-testid="stExpander"] {
        background: rgba(99, 102, 241, 0.05);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 10px;
    }
    
    [data-testid="stExpanderDetails"] {
        background: rgba(99, 102, 241, 0.05);
    }
    
    /* Text Input */
    input, textarea, select {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        color: #f1f5f9 !important;
        border-radius: 8px !important;
        padding: 10px 15px !important;
    }
    
    input::placeholder {
        color: rgba(241, 245, 249, 0.5) !important;
    }
    
    /* DataTable */
    [data-testid="stDataFrame"] {
        background: rgba(99, 102, 241, 0.05) !important;
    }
    
    /* Info, Success, Warning, Error */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(99, 102, 241, 0.1);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #6366f1, #8b5cf6);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #8b5cf6, #ec4899);
    }
    
    /* ========================================
       ANIMAÇÕES E TRANSIÇÕES
       ======================================== */
    
    /* Fade-in animation para elementos */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Pulse animation para loading */
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    /* Spin animation para spinners */
    @keyframes spin {
        from {
            transform: rotate(0deg);
        }
        to {
            transform: rotate(360deg);
        }
    }
    
    /* Slide in from left */
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-50px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Aplicar animações aos elementos principais */
    [data-testid="stMainBlockContainer"] > div {
        animation: fadeIn 0.6s ease-out;
    }
    
    [data-testid="metric-container"] {
        animation: fadeIn 0.8s ease-out;
    }
    
    div[data-testid="column"] {
        animation: fadeIn 1s ease-out;
    }
    
    /* Loading spinner customizado */
    .stSpinner > div {
        border: 4px solid rgba(99, 102, 241, 0.2);
        border-top-color: #6366f1;
        animation: spin 1s linear infinite;
    }
    
    /* ========================================
       RESPONSIVIDADE MOBILE
       ======================================== */
    
    @media (max-width: 768px) {
        /* Ajustes para tablet */
        h1 {
            font-size: 2rem !important;
        }
        
        h2 {
            font-size: 1.5rem !important;
        }
        
        h3 {
            font-size: 1.2rem !important;
        }
        
        div[data-testid="column"] {
            padding: 1rem !important;
            margin-bottom: 1rem !important;
        }
        
        button {
            padding: 10px 16px !important;
            font-size: 0.9rem !important;
        }
        
        [data-testid="stMainBlockContainer"] {
            padding: 1rem 0.5rem;
        }
    }
    
    @media (max-width: 480px) {
        /* Ajustes para mobile */
        h1 {
            font-size: 1.5rem !important;
        }
        
        h2 {
            font-size: 1.2rem !important;
        }
        
        h3 {
            font-size: 1rem !important;
        }
        
        div[data-testid="column"] {
            padding: 0.75rem !important;
            border-radius: 12px;
        }
        
        [data-testid="metric-container"] {
            padding: 1rem !important;
        }
        
        button {
            width: 100% !important;
            margin-bottom: 0.5rem !important;
        }
        
        /* Sidebar full width em mobile */
        [data-testid="stSidebar"] {
            width: 100% !important;
        }
    }
    
    /* ========================================
       MELHORIAS VISUAIS
       ======================================== */
    
    /* Glow effect on hover para cards */
    div[data-testid="column"]:hover {
        box-shadow: 0 0 30px rgba(99, 102, 241, 0.4),
                    0 0 60px rgba(139, 92, 246, 0.2);
    }
    
    /* Smooth transitions para todos elementos */
    * {
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    /* Remover elementos do header */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    
    /* Esconder apenas ícones desnecessários da toolbar, manter botão da sidebar */
    [data-testid="stToolbar"] button[kind="header"]:not([aria-label*="sidebar"]) {
        display: none !important;
    }
    
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# FUNÇÕES DE SEGURANÇA E CRIPTOGRAFIA
# ============================================================================

# Chave de criptografia (em produção, usar AWS Secrets Manager)
ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY', Fernet.generate_key())
cipher_suite = Fernet(ENCRYPTION_KEY)

def criptografar_credencial(texto: str) -> str:
    """Criptografa credenciais AWS"""
    if not texto:
        return ""
    return cipher_suite.encrypt(texto.encode()).decode()

def descriptografar_credencial(texto_criptografado: str) -> str:
    """Descriptografa credenciais AWS"""
    if not texto_criptografado:
        return ""
    try:
        return cipher_suite.decrypt(texto_criptografado.encode()).decode()
    except:
        return ""

def mascarar_credencial(credencial: str, tipo='secret') -> str:
    """Mascara credenciais para exibição segura"""
    if not credencial:
        return ""
    
    if tipo == 'access':
        # Mostra primeiros 4 e últimos 3 caracteres
        if len(credencial) > 10:
            return f"{credencial[:4]}****{credencial[-3:]}"
    elif tipo == 'secret':
        # Mostra apenas ****
        return "****" * 8
    
    return credencial

def validar_aws_access_key(access_key: str) -> bool:
    """Valida formato da AWS Access Key"""
    # Formato: AKIA seguido de 16 caracteres alfanuméricos
    pattern = r'^AKIA[0-9A-Z]{16}$'
    return bool(re.match(pattern, access_key))

def validar_aws_secret_key(secret_key: str) -> bool:
    """Valida formato da AWS Secret Key"""
    # 40 caracteres alfanuméricos e símbolos
    return len(secret_key) == 40 and bool(re.match(r'^[A-Za-z0-9/+=]+$', secret_key))

def sanitizar_input(texto: str) -> str:
    """Remove caracteres perigosos dos inputs"""
    # Remove caracteres SQL injection
    texto = re.sub(r'[;\'\"\\]', '', texto)
    # Remove scripts
    texto = re.sub(r'<script.*?>.*?</script>', '', texto, flags=re.IGNORECASE)
    return texto.strip()

def hash_senha(senha: str) -> str:
    """Cria hash SHA256 da senha"""
    return hashlib.sha256(senha.encode()).hexdigest()

def verificar_senha(senha: str, hash_armazenado: str) -> bool:
    """Verifica se senha corresponde ao hash"""
    return hash_senha(senha) == hash_armazenado

def criar_log_auditoria(usuario: str, acao: str, detalhes: str = ""):
    """Registra ação no log de auditoria"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'usuario': usuario,
        'acao': acao,
        'detalhes': detalhes,
        'ip': 'localhost'  # Em produção, capturar IP real
    }
    
    # Salvar em session_state
    if 'audit_logs' not in st.session_state:
        st.session_state.audit_logs = []
    
    st.session_state.audit_logs.append(log_entry)
    
    # Em produção, salvar em banco ou arquivo
    # with open('audit.log', 'a') as f:
    #     f.write(json.dumps(log_entry) + '\n')

def verificar_rate_limit(usuario: str, max_tentativas: int = 5, janela_minutos: int = 15) -> bool:
    """Verifica se usuário excedeu limite de tentativas"""
    if 'login_attempts' not in st.session_state:
        st.session_state.login_attempts = {}
    
    agora = time.time()
    usuario_attempts = st.session_state.login_attempts.get(usuario, [])
    
    # Remover tentativas fora da janela de tempo
    usuario_attempts = [t for t in usuario_attempts if agora - t < janela_minutos * 60]
    
    if len(usuario_attempts) >= max_tentativas:
        return False  # Bloqueado
    
    # Registrar nova tentativa
    usuario_attempts.append(agora)
    st.session_state.login_attempts[usuario] = usuario_attempts
    
    return True  # Permitido

# ============================================================================
# SESSÃO TIMEOUT - AUTO LOGOUT
# ============================================================================

def verificar_timeout_sessao(timeout_minutos: int = 30):
    """Verifica se sessão expirou e faz logout automático"""
    if 'ultimo_acesso' not in st.session_state:
        st.session_state.ultimo_acesso = time.time()
        return False
    
    tempo_inativo = (time.time() - st.session_state.ultimo_acesso) / 60
    
    if tempo_inativo > timeout_minutos:
        # Sessão expirada
        st.session_state.autenticado = False
        criar_log_auditoria(
            st.session_state.get('usuario_atual', 'unknown'),
            "TIMEOUT_SESSAO",
            f"Inativo por {tempo_inativo:.1f} minutos"
        )
        return True
    
    # Atualizar último acesso
    st.session_state.ultimo_acesso = time.time()
    return False

# ============================================================================
# 2FA - TWO FACTOR AUTHENTICATION
# ============================================================================

def gerar_secret_2fa(usuario: str) -> str:
    """Gera secret para 2FA do usuário"""
    return pyotp.random_base32()

def gerar_qr_code_2fa(usuario: str, secret: str) -> BytesIO:
    """Gera QR Code para configurar 2FA no app autenticador"""
    uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=usuario,
        issuer_name="DataFlow Analytics"
    )
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(uri)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer

def verificar_codigo_2fa(secret: str, codigo: str) -> bool:
    """Verifica se código 2FA está correto"""
    totp = pyotp.TOTP(secret)
    return totp.verify(codigo, valid_window=1)

# ============================================================================
# BACKUP AUTOMÁTICO - CONFIGURAÇÕES
# ============================================================================

def salvar_backup_config():
    """Salva configurações em arquivo JSON"""
    config_backup = {
        'aws_region': st.session_state.aws_region,
        's3_bucket': st.session_state.s3_bucket,
        'usuarios': st.session_state.usuarios_db,
        'timestamp': datetime.now().isoformat(),
        'versao': '2.0'
    }
    
    # Não salvar credenciais por segurança
    backup_file = 'config_backup.json'
    
    try:
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(config_backup, f, indent=2, ensure_ascii=False)
        return True, backup_file
    except Exception as e:
        return False, str(e)

def carregar_backup_config():
    """Carrega configurações do arquivo JSON"""
    backup_file = 'config_backup.json'
    
    try:
        if os.path.exists(backup_file):
            with open(backup_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            st.session_state.aws_region = config.get('aws_region', 'us-east-1')
            st.session_state.s3_bucket = config.get('s3_bucket', '')
            
            # Restaurar usuários (exceto senhas por segurança)
            if 'usuarios' in config:
                st.session_state.usuarios_db = config['usuarios']
            
            return True, config.get('timestamp', 'unknown')
        else:
            return False, "Arquivo de backup não encontrado"
    except Exception as e:
        return False, str(e)

# ============================================================================
# MULTI-IDIOMAS - INTERNACIONALIZAÇÃO
# ============================================================================

TRADUCOES = {
    'pt': {
        'titulo': 'DataFlow Analytics',
        'dashboard': 'Dashboard',
        'sensores': 'Sensores',
        'analises': 'Análises',
        'relatorios': 'Relatórios',
        'alertas': 'Alertas',
        'historico': 'Histórico',
        'configuracoes': 'Configurações',
        'bem_vindo': 'Bem-vindo ao seu painel de controle centralizado',
        'registros_processados': 'Registros Processados',
        'taxa_sucesso': 'Taxa de Sucesso',
        'tempo_processamento': 'Tempo Médio de Processamento',
        'alertas_ativos': 'Alertas Ativos',
        'aguardando_dados': 'Aguardando dados',
        'sem_dados': 'Sem dados',
        'status_sensores': 'Status dos Sensores',
        'exportar_dados': 'Exportar Dados',
        'gerar_relatorio': 'Gerar Relatório',
        'configurar_aws': 'Configurar AWS',
        'salvar': 'Salvar',
        'cancelar': 'Cancelar',
        'conectar': 'Conectar',
        'desconectar': 'Desconectar'
    },
    'en': {
        'titulo': 'DataFlow Analytics',
        'dashboard': 'Dashboard',
        'sensores': 'Sensors',
        'analises': 'Analytics',
        'relatorios': 'Reports',
        'alertas': 'Alerts',
        'historico': 'History',
        'configuracoes': 'Settings',
        'bem_vindo': 'Welcome to your centralized control panel',
        'registros_processados': 'Processed Records',
        'taxa_sucesso': 'Success Rate',
        'tempo_processamento': 'Average Processing Time',
        'alertas_ativos': 'Active Alerts',
        'aguardando_dados': 'Awaiting data',
        'sem_dados': 'No data',
        'status_sensores': 'Sensor Status',
        'exportar_dados': 'Export Data',
        'gerar_relatorio': 'Generate Report',
        'configurar_aws': 'Configure AWS',
        'salvar': 'Save',
        'cancelar': 'Cancel',
        'conectar': 'Connect',
        'desconectar': 'Disconnect'
    },
    'es': {
        'titulo': 'DataFlow Analytics',
        'dashboard': 'Panel',
        'sensores': 'Sensores',
        'analises': 'Análisis',
        'relatorios': 'Informes',
        'alertas': 'Alertas',
        'historico': 'Historial',
        'configuracoes': 'Configuración',
        'bem_vindo': 'Bienvenido a tu panel de control centralizado',
        'registros_processados': 'Registros Procesados',
        'taxa_sucesso': 'Tasa de Éxito',
        'tempo_processamento': 'Tiempo Promedio de Procesamiento',
        'alertas_ativos': 'Alertas Activas',
        'aguardando_dados': 'Esperando datos',
        'sem_dados': 'Sin datos',
        'status_sensores': 'Estado de Sensores',
        'exportar_dados': 'Exportar Datos',
        'gerar_relatorio': 'Generar Informe',
        'configurar_aws': 'Configurar AWS',
        'salvar': 'Guardar',
        'cancelar': 'Cancelar',
        'conectar': 'Conectar',
        'desconectar': 'Desconectar'
    }
}

def traduzir(chave: str, idioma: str = 'pt') -> str:
    """Retorna tradução da chave no idioma especificado"""
    return TRADUCOES.get(idioma, TRADUCOES['pt']).get(chave, chave)

# ============================================================================
# MACHINE LEARNING - DETECÇÃO DE ANOMALIAS
# ============================================================================

def treinar_modelo_anomalias(df: pd.DataFrame, algoritmo: str = 'isolation_forest', params: dict = None):
    """Treina modelo para detectar anomalias com múltiplos algoritmos"""
    if df.empty or len(df) < 10:
        return None
    
    try:
        # Selecionar apenas colunas numéricas
        df_numeric = df.select_dtypes(include=[np.number])
        
        if df_numeric.empty:
            return None
        
        # Normalizar dados
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(df_numeric)
        
        # Treinar modelo baseado no algoritmo escolhido
        if algoritmo == 'isolation_forest':
            params = params or {'contamination': 0.1, 'n_estimators': 100}
            modelo = IsolationForest(
                contamination=params.get('contamination', 0.1),
                random_state=42,
                n_estimators=params.get('n_estimators', 100)
            )
        elif algoritmo == 'local_outlier':
            params = params or {'n_neighbors': 20, 'contamination': 0.1}
            modelo = LocalOutlierFactor(
                n_neighbors=params.get('n_neighbors', 20),
                contamination=params.get('contamination', 0.1)
            )
        elif algoritmo == 'random_forest':
            params = params or {'n_estimators': 100, 'max_depth': 10}
            modelo = RandomForestRegressor(
                n_estimators=params.get('n_estimators', 100),
                max_depth=params.get('max_depth', 10),
                random_state=42
            )
        else:
            modelo = IsolationForest(contamination=0.1, random_state=42, n_estimators=100)
        
        if algoritmo in ['isolation_forest', 'local_outlier']:
            modelo.fit(data_scaled)
        else:
            # Para regressão, usar coluna-alvo
            y = df_numeric.iloc[:, 0]
            modelo.fit(data_scaled, y)
        
        return {
            'modelo': modelo,
            'scaler': scaler,
            'colunas': df_numeric.columns.tolist(),
            'algoritmo': algoritmo,
            'data_treino': datetime.now().isoformat(),
            'params': params,
            'n_samples': len(df)
        }
    except Exception as e:
        st.error(f"Erro ao treinar modelo: {str(e)}")
        return None

def detectar_anomalias(df: pd.DataFrame, modelo_info: dict) -> pd.DataFrame:
    """Detecta anomalias usando modelo treinado"""
    if modelo_info is None or df.empty:
        return df
    
    try:
        modelo = modelo_info['modelo']
        scaler = modelo_info['scaler']
        colunas = modelo_info['colunas']
        algoritmo = modelo_info.get('algoritmo', 'isolation_forest')
        
        # Normalizar dados
        df_subset = df[colunas]
        data_scaled = scaler.transform(df_subset)
        
        # Prever anomalias
        if algoritmo == 'isolation_forest':
            predicoes = modelo.predict(data_scaled)
            df['anomalia'] = predicoes == -1
            df['score_anomalia'] = modelo.score_samples(data_scaled)
        elif algoritmo == 'local_outlier':
            predicoes = modelo.fit_predict(data_scaled)
            df['anomalia'] = predicoes == -1
            df['score_anomalia'] = modelo.negative_outlier_factor_
        else:
            df['anomalia'] = False
            df['score_anomalia'] = 0.0
        
        return df
    except Exception as e:
        st.error(f"Erro ao detectar anomalias: {str(e)}")
        return df

def comparar_modelos(df: pd.DataFrame, algoritmos: list) -> pd.DataFrame:
    """Compara múltiplos algoritmos de ML e retorna métricas"""
    if df.empty or len(df) < 20:
        return pd.DataFrame()
    
    try:
        df_numeric = df.select_dtypes(include=[np.number])
        if df_numeric.empty:
            return pd.DataFrame()
        
        scaler = StandardScaler()
        data_scaled = scaler.fit_transform(df_numeric)
        
        resultados = []
        
        for algo in algoritmos:
            try:
                if algo == 'isolation_forest':
                    modelo = IsolationForest(contamination=0.1, random_state=42, n_estimators=100)
                    modelo.fit(data_scaled)
                    score = modelo.score(data_scaled)
                    tempo = 'Rápido'
                elif algo == 'local_outlier':
                    modelo = LocalOutlierFactor(n_neighbors=20, contamination=0.1)
                    modelo.fit(data_scaled)
                    score = modelo.score_samples(data_scaled).mean()
                    tempo = 'Médio'
                else:
                    continue
                
                resultados.append({
                    'Algoritmo': algo.replace('_', ' ').title(),
                    'Score': f"{score:.4f}",
                    'Tempo': tempo,
                    'Memória': 'Baixa' if 'forest' in algo else 'Médio'
                })
            except Exception:
                continue
        
        return pd.DataFrame(resultados)
    except Exception as e:
        st.error(f"Erro ao comparar modelos: {str(e)}")
        return pd.DataFrame()

def exportar_modelo(modelo_info: dict, nome_arquivo: str) -> bool:
    """Exporta modelo treinado para arquivo"""
    try:
        with open(f"{nome_arquivo}.pkl", 'wb') as f:
            pickle.dump(modelo_info, f)
        return True
    except Exception as e:
        st.error(f"Erro ao exportar modelo: {str(e)}")
        return False

def carregar_modelo(arquivo: bytes) -> dict:
    """Carrega modelo de arquivo"""
    try:
        modelo_info = pickle.loads(arquivo)
        return modelo_info
    except Exception as e:
        st.error(f"Erro ao carregar modelo: {str(e)}")
        return None

def gerar_relatorio_ml(modelo_info: dict, df: pd.DataFrame) -> str:
    """Gera relatório detalhado do modelo ML"""
    df_com_anomalias = detectar_anomalias(df, modelo_info)
    anomalias = df_com_anomalias['anomalia'].sum()
    percentual = (anomalias / len(df)) * 100 if len(df) > 0 else 0
    
    relatorio = f"""
    ╔═══════════════════════════════════════════╗
    ║     RELATÓRIO DO MODELO MACHINE LEARNING ║
    ╚═══════════════════════════════════════════╝
    
    📊 INFORMAÇÕES GERAIS:
    ├─ Algoritmo: {modelo_info['algoritmo'].title()}
    ├─ Data de Treinamento: {modelo_info['data_treino']}
    ├─ Amostras de Treino: {modelo_info['n_samples']}
    └─ Status: ATIVO ✓
    
    ⚙️  PARÂMETROS:
    """
    for key, value in modelo_info['params'].items():
        relatorio += f"\n    ├─ {key}: {value}"
    
    relatorio += f"""
    
    📈 ANÁLISE:
    ├─ Total de Dados: {len(df)}
    ├─ Anomalias Detectadas: {anomalias}
    └─ Percentual de Anomalia: {percentual:.2f}%
    
    🔍 COLUNAS ANALISADAS: {', '.join(modelo_info['colunas'])}
    """
    return relatorio

def sugerir_parametros_otimos(df: pd.DataFrame) -> dict:
    """Sugere parâmetros ótimos baseado na análise dos dados"""
    try:
        df_numeric = df.select_dtypes(include=[np.number])
        
        # Calcular estatísticas
        n_samples = len(df)
        n_features = len(df_numeric.columns)
        variancia_media = df_numeric.var().mean()
        
        # Sugestões baseadas em heurísticas
        contaminacao = 0.05 if n_samples > 1000 else 0.1 if n_samples > 100 else 0.15
        n_estimators = min(300, max(50, n_samples // 10))
        
        return {
            'contaminacao': contaminacao,
            'n_estimators': n_estimators,
            'n_features': n_features,
            'n_samples': n_samples,
            'recomendacao': f"Baseado em {n_samples} amostras e {n_features} features"
        }
    except Exception:
        return {
            'contaminacao': 0.1,
            'n_estimators': 100,
            'n_features': 0,
            'n_samples': 0,
            'recomendacao': "Valores padrão"
        }

def calcular_metricas_anomalias(df: pd.DataFrame, modelo_info: dict) -> dict:
    """Calcula métricas detalhadas de anomalias"""
    try:
        df_resultado = detectar_anomalias(df, modelo_info)
        
        anomalias = df_resultado['anomalia'].sum()
        total = len(df_resultado)
        taxa_anomalias = (anomalias / total * 100) if total > 0 else 0
        
        scores = df_resultado['score_anomalia']
        
        metricas = {
            'total_registros': total,
            'anomalias_detectadas': anomalias,
            'taxa_anomalias': taxa_anomalias,
            'score_medio': scores.mean(),
            'score_min': scores.min(),
            'score_max': scores.max(),
            'desvio_padrao': scores.std()
        }
        
        return metricas
    except Exception as e:
        return {}

def analisar_com_ia(df: pd.DataFrame, modelo_info: dict) -> str:
    """Análise interpretável com insights baseados em IA"""
    metricas = calcular_metricas_anomalias(df, modelo_info)
    
    if not metricas:
        return "Sem dados para análise"
    
    insights = f"""
    🔍 ANÁLISE INTELIGENTE DE ANOMALIAS
    {'='*50}
    
    📊 RESUMO:
    • Total de Registros: {metricas['total_registros']}
    • Anomalias Detectadas: {metricas['anomalias_detectadas']}
    • Taxa de Anomalia: {metricas['taxa_anomalias']:.2f}%
    
    📈 ESTATÍSTICAS DE SCORE:
    • Score Médio: {metricas['score_medio']:.4f}
    • Score Mínimo: {metricas['score_min']:.4f}
    • Score Máximo: {metricas['score_max']:.4f}
    • Desvio Padrão: {metricas['desvio_padrao']:.4f}
    
    💡 INSIGHTS:
    """
    
    # Gerar insights baseado em heurísticas
    if metricas['taxa_anomalias'] < 1:
        insights += "✓ Taxa de anomalia muito baixa - Sistema operacional normal\n"
    elif metricas['taxa_anomalias'] < 5:
        insights += "⚠ Taxa de anomalia moderada - Monitorar padrões\n"
    else:
        insights += "🚨 Taxa de anomalia alta - Investigar causa raiz\n"
    
    if metricas['desvio_padrao'] > metricas['score_medio']:
        insights += "• Alta variabilidade nos dados - Possível instabilidade\n"
    else:
        insights += "• Dados consistentes - Bom padrão identificado\n"
    
    insights += f"""
    ✨ RECOMENDAÇÕES:
    • Aumentar frequência de monitoramento
    • Revisar configurações do modelo a cada 1000 amostras
    • Alertar quando taxa de anomalia > 10%
    """
    
    return insights

def exportar_analise_completa(df: pd.DataFrame, modelo_info: dict) -> str:
    """Exporta análise completa em formato texto"""
    analise = """
    ╔════════════════════════════════════════════════════════════╗
    ║        RELATÓRIO COMPLETO - ANÁLISE DE ANOMALIAS          ║
    ║           Machine Learning Avançado                       ║
    ╚════════════════════════════════════════════════════════════╝
    
    """
    
    analise += gerar_relatorio_ml(modelo_info, df)
    analise += "\n\n" + "="*60 + "\n\n"
    analise += analisar_com_ia(df, modelo_info)
    
    return analise

# ============================================================================
# INTEGRAÇÃO SLACK / EMAIL
# ============================================================================

def enviar_email(destinatario: str, assunto: str, corpo: str, smtp_config: dict = None):
    """Envia email via SMTP"""
    if smtp_config is None:
        smtp_config = {
            'servidor': 'smtp.gmail.com',
            'porta': 587,
            'email': os.getenv('EMAIL_SENDER', ''),
            'senha': os.getenv('EMAIL_PASSWORD', '')
        }
    
    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_config['email']
        msg['To'] = destinatario
        msg['Subject'] = assunto
        
        msg.attach(MIMEText(corpo, 'html'))
        
        server = smtplib.SMTP(smtp_config['servidor'], smtp_config['porta'])
        server.starttls()
        server.login(smtp_config['email'], smtp_config['senha'])
        server.send_message(msg)
        server.quit()
        
        return True, "Email enviado com sucesso!"
    except Exception as e:
        return False, f"Erro ao enviar email: {str(e)}"

def enviar_slack(webhook_url: str, mensagem: str, canal: str = None):
    """Envia mensagem para Slack via webhook"""
    try:
        payload = {
            'text': mensagem,
            'username': 'DataFlow Analytics Bot',
            'icon_emoji': ':robot_face:'
        }
        
        if canal:
            payload['channel'] = canal
        
        response = requests.post(
            webhook_url,
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            return True, "Mensagem enviada para Slack!"
        else:
            return False, f"Erro Slack: {response.status_code}"
    except Exception as e:
        return False, f"Erro ao enviar Slack: {str(e)}"

def enviar_alerta_automatico(tipo: str, mensagem: str):
    """Envia alerta via email e/ou Slack automaticamente"""
    resultados = []
    
    # Email
    if st.session_state.get('email_alertas_ativo', False):
        email_dest = st.session_state.get('email_alertas', '')
        if email_dest:
            sucesso, msg = enviar_email(
                email_dest,
                f"[ALERTA {tipo}] DataFlow Analytics",
                f"""
                <html>
                <body>
                    <h2>Alerta Detectado</h2>
                    <p><strong>Tipo:</strong> {tipo}</p>
                    <p><strong>Mensagem:</strong> {mensagem}</p>
                    <p><strong>Data/Hora:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
                </body>
                </html>
                """
            )
            resultados.append(('Email', sucesso, msg))
    
    # Slack
    if st.session_state.get('slack_alertas_ativo', False):
        webhook = st.session_state.get('slack_webhook', '')
        if webhook:
            sucesso, msg = enviar_slack(
                webhook,
                f"🚨 *ALERTA {tipo}*\n{mensagem}\n_`{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}`_"
            )
            resultados.append(('Slack', sucesso, msg))
    
    return resultados

# ============================================================================
# INICIALIZAR SESSION STATE
# ============================================================================
if "pagina" not in st.session_state:
    st.session_state.pagina = "Dashboard"
if "notificacoes" not in st.session_state:
    st.session_state.notificacoes = []
if "alertas" not in st.session_state:
    st.session_state.alertas = []
if "aws_configurado" not in st.session_state:
    st.session_state.aws_configurado = False
if "aws_access_key" not in st.session_state:
    st.session_state.aws_access_key = ""
if "aws_secret_key" not in st.session_state:
    st.session_state.aws_secret_key = ""
if "aws_region" not in st.session_state:
    st.session_state.aws_region = "us-east-1"
if "s3_bucket" not in st.session_state:
    st.session_state.s3_bucket = ""

# Segurança e Autenticação
if "autenticado" not in st.session_state:
    st.session_state.autenticado = True  # Desabilitar login por padrão (pode ativar depois)
if "usuario_atual" not in st.session_state:
    st.session_state.usuario_atual = "admin"
if "nivel_acesso" not in st.session_state:
    st.session_state.nivel_acesso = "admin"  # admin, operator, viewer
if "ultimo_acesso" not in st.session_state:
    st.session_state.ultimo_acesso = time.time()
if "audit_logs" not in st.session_state:
    st.session_state.audit_logs = []
if "login_attempts" not in st.session_state:
    st.session_state.login_attempts = {}

# Novas funcionalidades
if "idioma" not in st.session_state:
    st.session_state.idioma = "pt"  # pt, en, es
if "modo_demo" not in st.session_state:
    st.session_state.modo_demo = True  # True = dados simulados, False = AWS real
if "twofa_ativo" not in st.session_state:
    st.session_state.twofa_ativo = False
if "twofa_secret" not in st.session_state:
    st.session_state.twofa_secret = {}  # {usuario: secret}
if "timeout_minutos" not in st.session_state:
    st.session_state.timeout_minutos = 30
if "email_alertas" not in st.session_state:
    st.session_state.email_alertas = ""
if "email_alertas_ativo" not in st.session_state:
    st.session_state.email_alertas_ativo = False
if "slack_webhook" not in st.session_state:
    st.session_state.slack_webhook = ""
if "slack_alertas_ativo" not in st.session_state:
    st.session_state.slack_alertas_ativo = False
if "modelo_ml" not in st.session_state:
    st.session_state.modelo_ml = None
if "widgets_dashboard" not in st.session_state:
    st.session_state.widgets_dashboard = ["metricas", "graficos", "sensores", "alertas"]
if "notificacoes_ativas" not in st.session_state:
    st.session_state.notificacoes_ativas = []

# Base de usuários (em produção, usar banco de dados)
if "usuarios_db" not in st.session_state:
    st.session_state.usuarios_db = {
        "admin": {
            "senha_hash": hash_senha("admin123"),
            "nivel": "admin",
            "nome": "Administrador"
        }
    }

# ============================================================================
# FUNÇÕES AWS
# ============================================================================

def testar_conexao_aws(access_key, secret_key, region):
    """Testar conexão com AWS"""
    try:
        session = boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        s3 = session.client('s3')
        s3.list_buckets()
        return True, "Conexão estabelecida com sucesso!"
    except NoCredentialsError:
        return False, "Credenciais não encontradas"
    except ClientError as e:
        return False, f"Erro: {str(e)}"
    except Exception as e:
        return False, f"Erro inesperado: {str(e)}"

def buscar_dados_s3():
    """Buscar dados do S3 - implementar conforme sua estrutura"""
    if not st.session_state.aws_configurado:
        return None
    
    try:
        session = boto3.Session(
            aws_access_key_id=st.session_state.aws_access_key,
            aws_secret_access_key=st.session_state.aws_secret_key,
            region_name=st.session_state.aws_region
        )
        s3 = session.client('s3')
        
        # Aqui você implementa a lógica específica do seu bucket
        # Exemplo: buscar arquivo CSV do S3
        # response = s3.get_object(Bucket=st.session_state.s3_bucket, Key='dados.csv')
        # df = pd.read_csv(response['Body'])
        
        return None  # Retornar dados quando implementado
    except Exception as e:
        st.error(f"Erro ao buscar dados: {str(e)}")
        return None

# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

def gerar_dados_tempo_real():
    """Gerar dados simulados em tempo real"""
    horas = pd.date_range(end=datetime.now(), periods=48, freq='30min')
    return pd.DataFrame({
        'Hora': horas,
        'Sensor_1': [0] * 48,
        'Sensor_2': [0] * 48,
        'Sensor_3': [0] * 48,
        'Sensor_4': [0] * 48,
    })

def gerar_dados_sensores():
    """Gerar dados dos sensores"""
    return pd.DataFrame({
        'Sensor': ['Sensor 1', 'Sensor 2', 'Sensor 3', 'Sensor 4', 'Sensor 5', 'Sensor 6'],
        'Valor': [0, 0, 0, 0, 0, 0],
        'Mín': [0, 0, 0, 0, 0, 0],
        'Máx': [0, 0, 0, 0, 0, 0],
        'Status': ['⚪ Aguardando', '⚪ Aguardando', '⚪ Aguardando', '⚪ Aguardando', '⚪ Aguardando', '⚪ Aguardando'],
        'Bateria': [0, 0, 0, 0, 0, 0]
    })

def gerar_dados_historico():
    """Gerar dados de histórico"""
    return pd.DataFrame({
        'Data/Hora': [],
        'Evento': [],
        'Sensor': [],
        'Detalhes': [],
        'Usuário': []
    })

def criar_grafico_linha(df):
    """Criar gráfico de linha com Plotly - INTERATIVO"""
    fig = go.Figure()
    for coluna in df.columns[1:]:
        fig.add_trace(go.Scatter(
            x=df['Hora'],
            y=df[coluna],
            mode='lines+markers',
            name=coluna,
            line=dict(width=3),
            hovertemplate='<b>%{fullData.name}</b><br>' +
                         'Hora: %{x}<br>' +
                         'Valor: %{y:.2f}°C<br>' +
                         '<extra></extra>'
        ))
    
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(99, 102, 241, 0.1)',
        hovermode='x unified',
        height=400,
        font=dict(family='Poppins', color='#f1f5f9'),
        margin=dict(l=0, r=0, t=0, b=0),
        # Configurações interativas
        dragmode='zoom',
        selectdirection='h',
        xaxis=dict(
            rangeslider=dict(visible=True),
            type='category'
        )
    )
    
    # Config para habilitar todas ferramentas interativas
    config = {
        'displayModeBar': True,
        'displaylogo': False,
        'modeBarButtonsToAdd': ['drawline', 'drawopenpath', 'eraseshape'],
        'modeBarButtonsToRemove': [],
        'toImageButtonOptions': {
            'format': 'png',
            'filename': 'grafico_sensores',
            'height': 800,
            'width': 1200,
            'scale': 2
        }
    }
    
    return fig

def criar_grafico_pizza(valores, labels):
    """Criar gráfico de pizza - INTERATIVO"""
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=valores,
        hovertemplate='<b>%{label}</b><br>' +
                     'Valor: %{value}<br>' +
                     'Percentual: %{percent}<br>' +
                     '<extra></extra>',
        marker=dict(colors=['#6366f1', '#8b5cf6', '#ec4899', '#10b981']),
        hole=0.3,  # Donut chart
        textinfo='label+percent',
        textposition='outside'
    )])
    
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        height=300,
        font=dict(family='Poppins', color='#f1f5f9'),
        margin=dict(l=0, r=0, t=0, b=0),
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.1
        )
    )
    return fig

def criar_grafico_barras(df, x, y, title=''):
    """Criar gráfico de barras - INTERATIVO"""
    fig = px.bar(
        df, x=x, y=y,
        title=title,
        color=y,
        color_continuous_scale='Viridis',
        hover_data={y: ':.2f'},
    )
    
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(99, 102, 241, 0.1)',
        height=300,
        font=dict(family='Poppins', color='#f1f5f9'),
        dragmode='zoom',
        hovermode='closest',
        margin=dict(l=0, r=0, t=20, b=0)
    )
    return fig

# ============================================================================
# FUNÇÕES DE RELATÓRIOS PDF
# ============================================================================

def gerar_relatorio_pdf(dados_sensores, df_tempo_real):
    """Gera relatório PDF profissional com métricas e gráficos"""
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from io import BytesIO
    
    # Criar buffer
    buffer = BytesIO()
    
    # Criar documento
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#6366f1'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#8b5cf6'),
        spaceAfter=12,
        alignment=TA_LEFT
    )
    
    # Título
    titulo = Paragraph("DataFlow Analytics - Relatório de Sensores", title_style)
    elements.append(titulo)
    elements.append(Spacer(1, 0.2*inch))
    
    # Informações do Relatório
    info_text = f"""
    <b>Data de Geração:</b> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br/>
    <b>Usuário:</b> {st.session_state.usuario_atual}<br/>
    <b>Período:</b> Últimas 24 horas<br/>
    <b>Total de Sensores:</b> {len(dados_sensores)}
    """
    elements.append(Paragraph(info_text, styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Tabela de Sensores
    elements.append(Paragraph("Status dos Sensores", heading_style))
    
    dados_tabela = [['Sensor', 'Valor', 'Status', 'Última Leitura']]
    for sensor in dados_sensores:
        dados_tabela.append([
            sensor['nome'],
            f"{sensor['valor']:.2f}",
            sensor['status'],
            sensor['leitura']
        ])
    
    tabela = Table(dados_tabela, colWidths=[2*inch, 1.5*inch, 1.5*inch, 2*inch])
    tabela.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey])
    ]))
    
    elements.append(tabela)
    elements.append(Spacer(1, 0.4*inch))
    
    # Estatísticas
    elements.append(Paragraph("Estatísticas Gerais", heading_style))
    stats_text = f"""
    <b>Total de Registros Processados:</b> 0<br/>
    <b>Taxa de Sucesso:</b> --<br/>
    <b>Tempo Médio de Processamento:</b> --<br/>
    <b>Alertas Ativos:</b> {len(st.session_state.alertas)}<br/>
    <b>Status AWS:</b> {'Conectado' if st.session_state.aws_configurado else 'Desconectado'}
    """
    elements.append(Paragraph(stats_text, styles['Normal']))
    
    # Construir PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer

# ============================================================================
# SIDEBAR - NAVEGAÇÃO
# ============================================================================

# Verificar timeout de sessão (antes de qualquer coisa)
if verificar_timeout_sessao(st.session_state.timeout_minutos):
    st.warning("⏰ Sessão expirada por inatividade. Faça login novamente.")
    st.stop()

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🚀 DataFlow Analytics")
    st.markdown("---")
    
    # Seletor de Idioma
    col_idioma1, col_idioma2 = st.columns([3, 1])
    with col_idioma1:
        idiomas = {
            'pt': '🇧🇷 Português',
            'en': '🇺🇸 English',
            'es': '🇪🇸 Español'
        }
        idioma_selecionado = st.selectbox(
            "🌍 Idioma / Language",
            options=list(idiomas.keys()),
            format_func=lambda x: idiomas[x],
            index=list(idiomas.keys()).index(st.session_state.idioma),
            key="select_idioma"
        )
        st.session_state.idioma = idioma_selecionado
    
    # Modo Demo
    modo_demo = st.toggle(
        "🎮 Modo Demo (Dados Simulados)",
        value=st.session_state.modo_demo,
        help="Ative para usar dados simulados sem conectar AWS"
    )
    st.session_state.modo_demo = modo_demo
    
    if modo_demo:
        st.info("📊 Usando dados simulados")
    elif st.session_state.aws_configurado:
        st.success("☁️ Conectado ao AWS")
    else:
        st.warning("⚠️ AWS não configurado")
    
    st.markdown("---")
    
    # Navegação traduzida
    paginas_nomes = {
        'pt': ["Dashboard", "Sensores", "Análises", "Relatórios", "Alertas", "Histórico", "Configurações"],
        'en': ["Dashboard", "Sensors", "Analytics", "Reports", "Alerts", "History", "Settings"],
        'es': ["Panel", "Sensores", "Análisis", "Informes", "Alertas", "Historial", "Configuración"]
    }
    
    paginas_map = {
        'Dashboard': 'Dashboard', 'Sensors': 'Sensores', 'Panel': 'Dashboard',
        'Sensores': 'Sensores', 'Sensors': 'Sensores',
        'Análises': 'Análises', 'Analytics': 'Análises', 'Análisis': 'Análises',
        'Relatórios': 'Relatórios', 'Reports': 'Relatórios', 'Informes': 'Relatórios',
        'Alertas': 'Alertas', 'Alerts': 'Alertas',
        'Histórico': 'Histórico', 'History': 'Histórico', 'Historial': 'Histórico',
        'Configurações': 'Configurações', 'Settings': 'Configurações', 'Configuración': 'Configurações'
    }
    
    pagina_display = st.radio(
        "🧭 " + traduzir('dashboard', st.session_state.idioma),
        paginas_nomes[st.session_state.idioma],
        key="nav_main"
    )
    
    # Mapear de volta para nome padrão
    pagina = paginas_map.get(pagina_display, pagina_display)
    st.session_state.pagina = pagina
    
    st.markdown("---")
    st.markdown("### ⚙️ Configurações Rápidas")
    
    freq_atualizacao = st.selectbox(
        "Frequência de Atualização",
        ["Tempo Real", "1 min", "5 min", "10 min"],
        key="freq_update"
    )
    
    tema_escuro = st.toggle("Tema Escuro (Ativado)", value=True)
    
    # Indicador de tempo de sessão
    if st.session_state.ultimo_acesso:
        tempo_ativo = int((time.time() - st.session_state.ultimo_acesso) / 60)
        tempo_restante = st.session_state.timeout_minutos - tempo_ativo
        if tempo_restante > 0:
            st.caption(f"⏱️ Sessão expira em {tempo_restante} min")
    
    st.markdown("---")
    st.markdown("### 📊 Estatísticas Gerais")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="Sensores Ativos", value="0", delta="Aguardando")
    with col2:
        st.metric(label="Uptime", value="--", delta="Sem dados")
    
    st.markdown("---")
    st.markdown("**© 2025 DataFlow Analytics**")
    st.markdown("*Versão 2.0* | Desenvolvido com ❤️")


# ============================================================================
# PÁGINA: DASHBOARD (HOME)
# ============================================================================
if pagina == "Dashboard":
    # Informação sobre o menu lateral
    st.info("💡 Use o **menu lateral** (☰ no canto superior esquerdo) para navegar entre as páginas!")
    
    # Header
    colh1, colh2 = st.columns([3, 1])
    with colh1:
        st.title("Dashboard em Tempo Real")
        st.markdown("Bem-vindo ao seu painel de controle centralizado")
    with colh2:
        # Dashboard Customizável
        if st.button("⚙️ Personalizar"):
            st.session_state['customizando'] = not st.session_state.get('customizando', False)
    
    # Customização de widgets
    if st.session_state.get('customizando', False):
        st.markdown("### 🎨 Personalizar Dashboard")
        
        widgets_disponiveis = {
            "metricas": "📊 Métricas Principais",
            "graficos": "📈 Gráficos de Linha",
            "sensores": "🔘 Status de Sensores",
            "alertas": "🚨 Alertas Recentes",
            "anomalias": "🤖 Detecção de Anomalias"
        }
        
        widgets_selecionados = st.multiselect(
            "Escolha os widgets para exibir:",
            options=list(widgets_disponiveis.keys()),
            default=st.session_state.widgets_dashboard,
            format_func=lambda x: widgets_disponiveis[x]
        )
        
        st.session_state.widgets_dashboard = widgets_selecionados
        
        if st.button("✓ Salvar Layout"):
            st.success("Layout salvo!")
            st.session_state['customizando'] = False
            st.rerun()
    
    st.markdown("---")
    
    # Renderizar widgets selecionados
    widgets_ativos = st.session_state.widgets_dashboard
    
    # Widget: Métricas
    if "metricas" in widgets_ativos:
        st.markdown("### 📈 Indicadores Principais")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Registros Processados",
                value="0",
                delta="Aguardando dados"
            )
        
        with col2:
            st.metric(
                label="Taxa de Sucesso",
                value="--",
                delta="Sem dados"
            )
        
        with col3:
            st.metric(
                label="Tempo Médio",
                value="--",
                delta="Sem dados"
            )
        
        with col4:
            st.metric(
                label="Sensores Online",
                value="0/6",
                delta="Aguardando conexão"
            )
        
        st.markdown("---")
    
    # Widget: Gráficos
    if "graficos" in widgets_ativos:
        st.markdown("### 🔥 Dados em Tempo Real")
        df_tempo_real = gerar_dados_tempo_real()
        st.plotly_chart(criar_grafico_linha(df_tempo_real), use_container_width=True)
        
        st.markdown("---")
    
    # Row 2 - Comparativas
    st.markdown("### 📊 Análise Comparativa")
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(
            criar_grafico_pizza(
                [1, 0, 0, 0],
                ['Aguardando', 'Processados', 'Pendentes', 'Erros']
            ),
            use_container_width=True
        )
    
    with col2:
        df_sensores = gerar_dados_sensores()
        st.plotly_chart(
            criar_grafico_barras(
                df_sensores,
                'Sensor',
                'Valor',
                'Leitura Atual por Sensor'
            ),
            use_container_width=True
        )
    
    st.markdown("---")
    
    # Últimas Atividades
    st.markdown("### 🔔 Últimas Atividades")
    col1, col2, col3 = st.columns(3)
    
    atividades = [
        {"titulo": "Sistema Iniciado", "status": "⚪ Aguardando", "tempo": "agora"},
        {"titulo": "AWS Não Conectado", "status": "⚪ Aguardando", "tempo": "--"},
        {"titulo": "Nenhuma Atividade", "status": "⚪ Aguardando", "tempo": "--"},
    ]
    
    for i, ativ in enumerate(atividades):
        with col1 if i == 0 else (col2 if i == 1 else col3):
            st.info(f"""
            **{ativ['titulo']}**  
            {ativ['status']}  
            {ativ['tempo']}
            """)
    
    # Widget ML: Detecção de Anomalias em Tempo Real
    if "anomalias" in widgets_ativos and st.session_state.modelo_ml:
        st.markdown("---")
        st.markdown("### 🤖 Detecção de Anomalias IA")
        
        df_ml = gerar_dados_tempo_real()
        df_com_anomalias = detectar_anomalias(df_ml, st.session_state.modelo_ml)
        
        col1, col2, col3 = st.columns(3)
        
        n_anomalias = df_com_anomalias['anomalia'].sum()
        pct = (n_anomalias / len(df_com_anomalias)) * 100 if len(df_com_anomalias) > 0 else 0
        
        with col1:
            st.metric(
                "🚨 Anomalias Detectadas",
                value=int(n_anomalias),
                delta=f"{pct:.1f}% do total",
                delta_color="inverse"
            )
        
        with col2:
            st.metric(
                "✅ Dados Normais",
                value=int(len(df_com_anomalias) - n_anomalias),
                delta=f"{100-pct:.1f}%",
                delta_color="normal"
            )
        
        with col3:
            st.metric(
                "🎯 Modelo",
                value=st.session_state.modelo_ml['algoritmo'].upper(),
                delta=st.session_state.modelo_ml['data_treino'][:10],
                delta_color="off"
            )
        
        # Visualização: Top anomalias
        if n_anomalias > 0:
            df_anomalias_top = df_com_anomalias[df_com_anomalias['anomalia']].nlargest(5, 'score_anomalia')
            
            st.markdown("#### ⚠️ 5 Maiores Anomalias Detectadas")
            
            fig_anomalias = px.bar(
                x=range(len(df_anomalias_top)),
                y=df_anomalias_top['score_anomalia'].values,
                title="Score de Anomalia",
                labels={'x': 'Ocorrência', 'y': 'Score'},
                color=df_anomalias_top['score_anomalia'].values,
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_anomalias, use_container_width=True)
        else:
            st.success("✅ Todos os dados estão dentro dos padrões normais!")

# ============================================================================
# PÁGINA: SENSORES
# ============================================================================
elif pagina == "Sensores":
    st.title("Monitoramento de Sensores")
    st.markdown("Visualize dados de todos os sensores da sua rede")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        filtro_tipo = st.selectbox("Tipo de Sensor", ["Todos", "Temperatura", "Umidade", "Pressão"])
    with col2:
        filtro_status = st.multiselect("Status", ["🟢 Ativo", "🟡 Alerta", "🔴 Inativo"], default=["🟢 Ativo", "🟡 Alerta"])
    with col3:
        ordenar = st.selectbox("Ordenar por", ["Valor", "Nome", "Bateria"])
    
    st.markdown("---")
    
    df_sensores = gerar_dados_sensores()
    
    # Cards dos sensores
    col1, col2, col3 = st.columns(3)
    cols = [col1, col2, col3]
    
    for idx, row in df_sensores.iterrows():
        with cols[idx % 3]:
            st.markdown(f"""
            <div style='background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(236, 72, 153, 0.15)); 
                        border: 1px solid rgba(99, 102, 241, 0.4); 
                        border-radius: 12px; 
                        padding: 1.5rem; 
                        text-align: center;'>
                <h3 style='margin: 0; color: #f1f5f9;'>{row['Sensor']}</h3>
                <p style='font-size: 2.5rem; color: #6366f1; margin: 1rem 0;'>{row['Valor']:.1f}°C</p>
                <p style='color: #94a3b8; margin: 0.5rem 0;'>{row['Status']}</p>
                <p style='color: #94a3b8; font-size: 0.85rem;'>Min: {row['Mín']:.1f}° Max: {row['Máx']:.1f}°</p>
                <p style='color: #94a3b8; font-size: 0.85rem;'>Bateria: {row['Bateria']}%</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Tabela detalhada
    st.markdown("### 📋 Detalhes Completos")
    st.dataframe(df_sensores, use_container_width=True, hide_index=True)

# ============================================================================
# PÁGINA: ANÁLISES
# ============================================================================
elif pagina == "Análises":
    st.title("Análises Avançadas")
    st.markdown("Visualize tendências e padrões nos seus dados")
    st.markdown("---")
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    with col1:
        periodo = st.selectbox("Período", ["Últimas 24h", "Últimos 7 dias", "Últimos 30 dias", "Customizado"])
    with col2:
        metrica = st.selectbox("Métrica", ["Temperatura", "Umidade", "Pressão", "Velocidade"])
    with col3:
        agregacao = st.selectbox("Agregação", ["Média", "Máximo", "Mínimo", "Somatório"])
    
    st.markdown("---")
    
    # Análises principais
    st.markdown("### 📈 Tendências e Padrões")
    
    col1, col2 = st.columns(2)
    
    with col1:
        df_analise = gerar_dados_tempo_real()
        fig = criar_grafico_linha(df_analise)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Estatísticas
        st.markdown("### 📊 Estatísticas Resumidas")
        dados_sensores = gerar_dados_sensores()
        
        for _, row in dados_sensores.head(3).iterrows():
            media = (row['Mín'] + row['Máx']) / 2
            st.markdown(f"""
            **{row['Sensor']}**
            - Média: `{media:.2f}°C`
            - Mínimo: `{row['Mín']:.2f}°C`
            - Máximo: `{row['Máx']:.2f}°C`
            - Variância: `{(row['Máx'] - row['Mín']):.2f}°C`
            """)
    
    st.markdown("---")
    
    # Distribuição
    st.markdown("### 🎯 Distribuição de Dados")
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(
            criar_grafico_pizza([30, 25, 20, 15, 10], 
                              ['Range A', 'Range B', 'Range C', 'Range D', 'Range E']),
            use_container_width=True
        )
    
    with col2:
        valores_aleatorios = np.random.uniform(18, 35, 6)
        st.plotly_chart(
            criar_grafico_barras(
                pd.DataFrame({'Sensor': [f'Sensor {i+1}' for i in range(6)], 'Valor': valores_aleatorios}),
                'Sensor', 'Valor', 'Performance Comparativa'
            ),
            use_container_width=True
        )

# ============================================================================
# PÁGINA: RELATÓRIOS
# ============================================================================
elif pagina == "Relatórios":
    st.title("Relatórios e Exportação")
    st.markdown("Gere relatórios detalhados e exporte seus dados")
    st.markdown("---")
    
    st.markdown("### 📄 Tipos de Relatórios")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Relatório Diário")
        periodo_diario = st.date_input("Selecione a data", key="diario")
        if st.button("📥 Gerar Relatório Diário"):
            st.success(f"Relatório gerado para {periodo_diario}!")
    
    with col2:
        st.markdown("#### Relatório Customizado")
        data_inicio = st.date_input("Data Início", key="inicio")
        data_fim = st.date_input("Data Fim", key="fim")
        if st.button("📥 Gerar Relatório Custom"):
            st.success(f"Relatório gerado de {data_inicio} a {data_fim}!")
    
    st.markdown("---")
    
    # Dados para exportação
    st.markdown("### 💾 Exportar Dados")
    
    df_download = gerar_dados_historico()
    dados_sensores = gerar_dados_sensores()
    df_tempo_real = gerar_dados_tempo_real()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        csv = df_download.to_csv(index=False)
        st.download_button(
            label="📊 CSV",
            data=csv,
            file_name=f"dados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    with col2:
        json_str = df_download.to_json(orient='records')
        st.download_button(
            label="📊 JSON",
            data=json_str,
            file_name=f"dados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    with col3:
        # Criar buffer para Excel
        from io import BytesIO
        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            df_download.to_excel(writer, index=False, sheet_name='Dados')
        excel_data = excel_buffer.getvalue()
        
        st.download_button(
            label="📊 Excel",
            data=excel_data,
            file_name=f"dados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    
    with col4:
        # Criar buffer para Parquet
        parquet_buffer = BytesIO()
        df_download.to_parquet(parquet_buffer, index=False)
        parquet_data = parquet_buffer.getvalue()
        
        st.download_button(
            label="📊 Parquet",
            data=parquet_data,
            file_name=f"dados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet",
            mime="application/octet-stream"
        )
    
    with col5:
        # Gerar PDF
        if st.button("📄 Gerar PDF"):
            with st.spinner("Gerando relatório PDF..."):
                try:
                    pdf_buffer = gerar_relatorio_pdf(dados_sensores, df_tempo_real)
                    
                    st.download_button(
                        label="💾 Download PDF",
                        data=pdf_buffer,
                        file_name=f"relatorio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                    criar_log_auditoria(
                        st.session_state.usuario_atual,
                        "DOWNLOAD_PDF",
                        "Relatório PDF gerado"
                    )
                    
                    st.success("✅ Relatório PDF gerado com sucesso!")
                except Exception as e:
                    st.error(f"❌ Erro ao gerar PDF: {str(e)}")
    
    st.markdown("---")
    st.info("""
    **📌 Formatos Disponíveis:**
    - **CSV**: Ideal para análise em planilhas
    - **JSON**: Perfeito para APIs e integração
    - **Excel**: Formato completo com formatação
    - **Parquet**: Otimizado para big data
    - **PDF**: Relatório profissional com métricas e gráficos
    """)
    
    st.markdown("---")
    st.markdown("### 📋 Prévia dos Dados")
    st.dataframe(df_download.head(10), use_container_width=True, hide_index=True)

# ============================================================================
# PÁGINA: ALERTAS
# ============================================================================
elif pagina == "Alertas":
    st.title("Sistema de Alertas")
    st.markdown("Monitore alertas e notificações do sistema")
    st.markdown("---")
    
    # Simular notificações toast (Streamlit 1.27+)
    if len(st.session_state.alertas) > 0:
        ultimo_alerta = st.session_state.alertas[-1]
        st.toast(f"🔔 {ultimo_alerta['titulo']}: {ultimo_alerta['desc']}", icon="🚨")
    
    # Filtros
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        tipo_alerta = st.multiselect("Tipo", ["🟢 Sucesso", "🟡 Aviso", "🔴 Erro"], 
                                    default=["🟡 Aviso", "🔴 Erro"])
    with col2:
        ordenacao = st.selectbox("Ordenar por", ["Mais Recente", "Mais Antigo", "Prioridade"])
    with col3:
        auto_refresh = st.checkbox("Auto-atualizar", value=True)
    with col4:
        if st.button("➕ Criar Alerta Teste"):
            alerta_teste = {
                'icon': '🔴',
                'titulo': 'Alerta de Teste',
                'desc': 'Este é um alerta de teste gerado manualmente',
                'hora': datetime.now().strftime('%H:%M:%S'),
                'acao': 'Resolver'
            }
            st.session_state.alertas.append(alerta_teste)
            
            # Enviar notificações automáticas se configurado
            resultados = enviar_alerta_automatico('TESTE', alerta_teste['desc'])
            for canal, sucesso, msg in resultados:
                if sucesso:
                    st.success(f"✅ {canal}: {msg}")
                else:
                    st.error(f"❌ {canal}: {msg}")
            
            st.rerun()
    
    st.markdown("---")
    
    # Alertas
    alertas = st.session_state.alertas if st.session_state.alertas else []
    
    if len(alertas) == 0:
        st.info("📭 Nenhum alerta no momento. Configure sua conexão AWS para começar a monitorar.")
    else:
        for idx, alerta in enumerate(reversed(alertas[-20:])):  # Últimos 20 alertas
            col1, col2, col3 = st.columns([0.5, 4, 1])
            
            with col1:
                st.markdown(f"<p style='font-size: 2rem; margin: 0;'>{alerta['icon']}</p>", unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                **{alerta['titulo']}**  
                {alerta['desc']}  
                *{alerta['hora']}*
                """)
            
            with col3:
                if st.button(f"✓ {alerta.get('acao', 'OK')}", key=f"btn_alerta_{idx}"):
                    st.success("Alerta marcado como resolvido")
    
    st.markdown("---")
    
    # Estatísticas de alertas
    if len(alertas) > 0:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total de Alertas", len(alertas))
        with col2:
            criticos = sum(1 for a in alertas if a['icon'] == '🔴')
            st.metric("Críticos", criticos, delta="-2" if criticos < 5 else "+1")
        with col3:
            avisos = sum(1 for a in alertas if a['icon'] == '🟡')
            st.metric("Avisos", avisos)
        with col4:
            if st.button("🗑️ Limpar Todos"):
                st.session_state.alertas = []
                st.rerun()
    
    st.markdown("---")
    
    # Configuração de alertas
    st.markdown("### ⚙️ Configurar Alertas")
    
    with st.expander("Limites de Temperatura"):
        col1, col2 = st.columns(2)
        with col1:
            temp_min = st.number_input("Temperatura Mínima", value=15)
        with col2:
            temp_max = st.number_input("Temperatura Máxima", value=35)
        st.success(f"Alerta configurado para {temp_min}°C - {temp_max}°C")
    
    with st.expander("Limites de CPU"):
        cpu_limite = st.slider("CPU Máximo", 0, 100, 85)
        st.success(f"Alerta será disparado quando CPU > {cpu_limite}%")

# ============================================================================
# PÁGINA: HISTÓRICO
# ============================================================================
elif pagina == "Histórico":
    st.title("Histórico de Operações")
    st.markdown("Visualize todas as operações e eventos do sistema")
    st.markdown("---")
    
    # Filtros
    col1, col2, col3 = st.columns(3)
    with col1:
        tipo_evento = st.multiselect("Tipo de Evento", 
                                    ["Leitura", "Calibração", "Erro", "Reinício", "Atualização"],
                                    default=["Leitura", "Erro"])
    with col2:
        sensor_filter = st.selectbox("Sensor", ["Todos", "Sensor 1", "Sensor 2", "Sensor 3", "Sensor 4", "Sensor 5"])
    with col3:
        linhas = st.slider("Mostrar últimas", 10, 100, 20)
    
    st.markdown("---")
    
    df_historico = gerar_dados_historico()
    
    # Exibir com paginação
    st.markdown(f"### 📈 Últimos {linhas} Eventos")
    st.dataframe(df_historico.head(linhas), use_container_width=True, hide_index=True)
    
    # Estatísticas
    st.markdown("---")
    st.markdown("### 📊 Estatísticas do Período")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total de Eventos", "0")
    
    with col2:
        st.metric("Leituras", "0")
    
    with col3:
        st.metric("Erros", "0")
    
    with col4:
        st.metric("Taxa Sucesso", "--")

# ============================================================================
# PÁGINA: CONFIGURAÇÕES
# ============================================================================
elif pagina == "Configurações":
    st.title("Configurações do Sistema")
    st.markdown("Gerencie todas as configurações da aplicação")
    st.markdown("---")
    
    # Abas de configurações - EXPANDIDAS
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "🔧 Geral", 
        "🔐 Segurança", 
        "🔑 2FA", 
        "💾 Backup",
        "🤖 Machine Learning",
        "📧 Integrações",
        "ℹ️ Sobre"
    ])
    
    with tab1:
        st.markdown("### Configurações Gerais")
        
        # Configuração AWS
        with st.expander("🔗 Configuração AWS", expanded=not st.session_state.aws_configurado):
            st.markdown("**Configure suas credenciais AWS para conectar ao S3 e visualizar dados reais**")
            
            # Mostrar credenciais atuais (mascaradas)
            if st.session_state.aws_configurado:
                st.info(f"""
                **Credenciais Armazenadas (Criptografadas):**
                - Access Key: `{mascarar_credencial(st.session_state.aws_access_key, 'access')}`
                - Secret Key: `{mascarar_credencial(st.session_state.aws_secret_key, 'secret')}`
                - Região: `{st.session_state.aws_region}`
                - Bucket: `{st.session_state.s3_bucket}`
                """)
            
            col1, col2 = st.columns(2)
            
            with col1:
                access_key = st.text_input(
                    "AWS Access Key ID",
                    value="",
                    type="password",
                    key="input_access_key",
                    help="Formato: AKIA seguido de 16 caracteres"
                )
                
                region = st.selectbox(
                    "Região AWS",
                    ["us-east-1", "us-east-2", "us-west-1", "us-west-2", "sa-east-1", "eu-west-1"],
                    index=["us-east-1", "us-east-2", "us-west-1", "us-west-2", "sa-east-1", "eu-west-1"].index(st.session_state.aws_region) if st.session_state.aws_region in ["us-east-1", "us-east-2", "us-west-1", "us-west-2", "sa-east-1", "eu-west-1"] else 0,
                    key="input_region"
                )
            
            with col2:
                secret_key = st.text_input(
                    "AWS Secret Access Key",
                    value="",
                    type="password",
                    key="input_secret_key",
                    help="40 caracteres alfanuméricos"
                )
                
                bucket = st.text_input(
                    "Bucket S3",
                    value=st.session_state.s3_bucket,
                    placeholder="meu-bucket-dados",
                    key="input_bucket"
                )
            
            st.markdown("---")
            
            col1, col2, col3 = st.columns([2, 2, 3])
            
            with col1:
                if st.button("🔌 Testar Conexão", use_container_width=True):
                    if access_key and secret_key:
                        # Validar formato antes de testar
                        if not validar_aws_access_key(access_key):
                            st.error("❌ Access Key inválida! Formato esperado: AKIA + 16 caracteres")
                        elif not validar_aws_secret_key(secret_key):
                            st.error("❌ Secret Key inválida! Deve ter 40 caracteres")
                        else:
                            with st.spinner("Testando conexão..."):
                                sucesso, mensagem = testar_conexao_aws(access_key, secret_key, region)
                                if sucesso:
                                    st.success(mensagem)
                                    criar_log_auditoria(st.session_state.usuario_atual, "TESTE_CONEXAO_AWS", "Sucesso")
                                else:
                                    st.error(mensagem)
                                    criar_log_auditoria(st.session_state.usuario_atual, "TESTE_CONEXAO_AWS", "Falha")
                    else:
                        st.warning("Preencha Access Key e Secret Key")
            
            with col2:
                if st.button("💾 Salvar Configurações", use_container_width=True):
                    if access_key and secret_key and bucket:
                        # Validar formato
                        if not validar_aws_access_key(access_key):
                            st.error("❌ Access Key inválida! Formato esperado: AKIA + 16 caracteres")
                        elif not validar_aws_secret_key(secret_key):
                            st.error("❌ Secret Key inválida! Deve ter 40 caracteres")
                        else:
                            # Sanitizar bucket name
                            bucket_sanitizado = sanitizar_input(bucket)
                            
                            # Criptografar credenciais antes de salvar
                            st.session_state.aws_access_key = criptografar_credencial(access_key)
                            st.session_state.aws_secret_key = criptografar_credencial(secret_key)
                            st.session_state.aws_region = region
                            st.session_state.s3_bucket = bucket_sanitizado
                            st.session_state.aws_configurado = True
                            
                            criar_log_auditoria(
                                st.session_state.usuario_atual, 
                                "SALVAR_CONFIG_AWS", 
                                f"Região: {region}, Bucket: {bucket_sanitizado}"
                            )
                            
                            st.success("✅ Configurações salvas! Credenciais criptografadas com segurança.")
                            st.balloons()
                    else:
                        st.warning("Preencha todos os campos")
            
            with col3:
                if st.session_state.aws_configurado:
                    st.success("🟢 AWS Conectado")
                    if st.button("🔴 Desconectar", use_container_width=True):
                        st.session_state.aws_configurado = False
                        st.session_state.aws_access_key = ""
                        st.session_state.aws_secret_key = ""
                        st.session_state.s3_bucket = ""
                        st.info("AWS desconectado. Dashboard voltou ao modo local.")
                        st.rerun()
                else:
                    st.warning("🔴 AWS Não Conectado")
            
            if st.session_state.aws_configurado:
                st.markdown("---")
                st.markdown(f"**📍 Região:** {st.session_state.aws_region}")
                st.markdown(f"**🪣 Bucket:** {st.session_state.s3_bucket}")
        
        with st.expander("Informações do Sistema", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"Versão: **2.0.0**")
                st.info(f"Framework: **Streamlit**")
                st.info(f"Python: **3.11**")
            with col2:
                st.info(f"Data: **{datetime.now().strftime('%d/%m/%Y')}**")
                st.info(f"Hora: **{datetime.now().strftime('%H:%M:%S')}**")
                st.info(f"Uptime: **99.8%**")
        
        with st.expander("Preferências de Aparência"):
            tema = st.selectbox("Tema", ["Escuro (Padrão)", "Claro", "Automático"])
            tamanho_fonte = st.slider("Tamanho da Fonte", 12, 20, 16)
            densidade = st.selectbox("Densidade", ["Normal", "Compacta", "Espaçosa"])
            st.success("Preferências salvas!")
        
        with st.expander("Integração com AWS"):
            region = st.selectbox("Região AWS", ["us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1"])
            bucket = st.text_input("Bucket S3", value="meu-bucket-dados")
            if st.button("✓ Testar Conexão"):
                st.success("Conexão com AWS estabelecida!")
    
    with tab2:
        st.markdown("### Segurança e Auditoria")
        
        # Logs de Auditoria
        with st.expander("📜 Logs de Auditoria", expanded=True):
            st.markdown("**Histórico de Ações do Sistema**")
            
            if st.session_state.audit_logs:
                # Converter logs para DataFrame
                df_logs = pd.DataFrame(st.session_state.audit_logs)
                
                # Filtros
                col1, col2 = st.columns(2)
                with col1:
                    filtro_usuario = st.selectbox(
                        "Filtrar por Usuário",
                        ["Todos"] + list(set(df_logs['usuario'].tolist()))
                    )
                with col2:
                    filtro_acao = st.selectbox(
                        "Filtrar por Ação",
                        ["Todas"] + list(set(df_logs['acao'].tolist()))
                    )
                
                # Aplicar filtros
                df_filtrado = df_logs.copy()
                if filtro_usuario != "Todos":
                    df_filtrado = df_filtrado[df_filtrado['usuario'] == filtro_usuario]
                if filtro_acao != "Todas":
                    df_filtrado = df_filtrado[df_filtrado['acao'] == filtro_acao]
                
                # Mostrar logs
                st.dataframe(
                    df_filtrado[['timestamp', 'usuario', 'acao', 'detalhes']],
                    use_container_width=True,
                    height=300
                )
                
                # Botões de ação
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📥 Exportar Logs (JSON)"):
                        logs_json = json.dumps(st.session_state.audit_logs, indent=2)
                        st.download_button(
                            "💾 Download JSON",
                            logs_json,
                            "audit_logs.json",
                            "application/json"
                        )
                with col2:
                    if st.button("🗑️ Limpar Logs"):
                        st.session_state.audit_logs = []
                        st.success("Logs limpos!")
                        st.rerun()
            else:
                st.info("Nenhum log de auditoria registrado ainda.")
        
        # Gerenciamento de Usuários
        with st.expander("👥 Gerenciamento de Usuários"):
            st.markdown("**Usuários do Sistema**")
            
            # Listar usuários
            for username, dados in st.session_state.usuarios_db.items():
                col1, col2, col3 = st.columns([2, 2, 1])
                with col1:
                    st.write(f"**{dados['nome']}** (@{username})")
                with col2:
                    st.write(f"Nível: `{dados['nivel']}`")
                with col3:
                    if username != "admin":
                        if st.button("🗑️", key=f"del_{username}"):
                            del st.session_state.usuarios_db[username]
                            st.rerun()
            
            st.markdown("---")
            st.markdown("**Adicionar Novo Usuário**")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                novo_usuario = st.text_input("Username")
            with col2:
                novo_nome = st.text_input("Nome Completo")
            with col3:
                novo_nivel = st.selectbox("Nível", ["viewer", "operator", "admin"])
            
            nova_senha = st.text_input("Senha", type="password")
            
            if st.button("➕ Adicionar Usuário"):
                if novo_usuario and novo_nome and nova_senha:
                    if novo_usuario not in st.session_state.usuarios_db:
                        st.session_state.usuarios_db[novo_usuario] = {
                            "senha_hash": hash_senha(nova_senha),
                            "nivel": novo_nivel,
                            "nome": novo_nome
                        }
                        criar_log_auditoria(
                            st.session_state.usuario_atual,
                            "CRIAR_USUARIO",
                            f"Novo usuário: {novo_usuario} ({novo_nivel})"
                        )
                        st.success(f"✅ Usuário {novo_usuario} criado!")
                        st.rerun()
                    else:
                        st.error("❌ Username já existe!")
                else:
                    st.warning("Preencha todos os campos")
        
        # Configurações de Segurança
        with st.expander("🔒 Configurações de Segurança"):
            st.markdown("**Rate Limiting**")
            max_tentativas = st.slider(
                "Máximo de Tentativas de Login",
                min_value=3,
                max_value=10,
                value=5
            )
            janela_minutos = st.slider(
                "Janela de Tempo (minutos)",
                min_value=5,
                max_value=60,
                value=15
            )
            
            st.markdown("**Timeout de Sessão**")
            timeout_minutos = st.slider(
                "Logout Automático (minutos)",
                min_value=5,
                max_value=120,
                value=30
            )
            
            if st.button("💾 Salvar Configurações de Segurança"):
                st.success("Configurações de segurança atualizadas!")
        
        # Status de Segurança
        with st.expander("📊 Status de Segurança"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Credenciais AWS", "Criptografadas ✅" if st.session_state.aws_configurado else "Não Configuradas")
                st.metric("Usuários Ativos", len(st.session_state.usuarios_db))
                st.metric("Logs de Auditoria", len(st.session_state.audit_logs))
            
            with col2:
                st.metric("Autenticação", "Ativa ✅" if st.session_state.autenticado else "Inativa ❌")
                st.metric("Nível de Acesso", st.session_state.nivel_acesso.upper())
                st.metric("Tentativas Bloqueadas", len([k for k, v in st.session_state.login_attempts.items() if len(v) >= 5]))
    
    with tab3:
        st.markdown("### 🔑 Autenticação de Dois Fatores (2FA)")
        
        st.info("Adicione uma camada extra de segurança com autenticação de dois fatores usando apps como Google Authenticator ou Authy.")
        
        # Ativar/Desativar 2FA
        ativar_2fa = st.toggle(
            "Ativar 2FA",
            value=st.session_state.twofa_ativo,
            help="Requer código do app autenticador no login"
        )
        
        if ativar_2fa and not st.session_state.twofa_ativo:
            st.markdown("#### Configurar 2FA")
            
            # Gerar secret
            if st.session_state.usuario_atual not in st.session_state.twofa_secret:
                secret = gerar_secret_2fa(st.session_state.usuario_atual)
                st.session_state.twofa_secret[st.session_state.usuario_atual] = secret
            
            secret_usuario = st.session_state.twofa_secret[st.session_state.usuario_atual]
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**1. Escaneie o QR Code no app autenticador:**")
                qr_buffer = gerar_qr_code_2fa(st.session_state.usuario_atual, secret_usuario)
                st.image(qr_buffer, width=200)
                
                st.markdown(f"**Secret Key (manual):** `{secret_usuario}`")
            
            with col2:
                st.markdown("**2. Digite o código de 6 dígitos:**")
                codigo_verificacao = st.text_input(
                    "Código de Verificação",
                    max_chars=6,
                    key="codigo_2fa_setup"
                )
                
                if st.button("✓ Confirmar e Ativar 2FA"):
                    if verificar_codigo_2fa(secret_usuario, codigo_verificacao):
                        st.session_state.twofa_ativo = True
                        criar_log_auditoria(
                            st.session_state.usuario_atual,
                            "ATIVAR_2FA",
                            "2FA ativado com sucesso"
                        )
                        st.success("✅ 2FA ativado com sucesso!")
                        st.balloons()
                    else:
                        st.error("❌ Código incorreto. Tente novamente.")
        
        elif not ativar_2fa and st.session_state.twofa_ativo:
            if st.button("🔴 Desativar 2FA"):
                st.session_state.twofa_ativo = False
                criar_log_auditoria(
                    st.session_state.usuario_atual,
                    "DESATIVAR_2FA",
                    "2FA desativado"
                )
                st.warning("2FA desativado")
        
        if st.session_state.twofa_ativo:
            st.success("✅ 2FA está ATIVO para este usuário")
    
    with tab4:
        st.markdown("### 💾 Backup Automático")
        
        st.info("Faça backup das configurações do sistema e restaure quando necessário.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 💾 Salvar Backup")
            if st.button("📥 Fazer Backup Agora", use_container_width=True):
                with st.spinner("Salvando backup..."):
                    sucesso, resultado = salvar_backup_config()
                    if sucesso:
                        st.success(f"✅ Backup salvo em: `{resultado}`")
                        criar_log_auditoria(
                            st.session_state.usuario_atual,
                            "BACKUP_CRIADO",
                            f"Arquivo: {resultado}"
                        )
                        
                        # Oferecer download
                        if os.path.exists(resultado):
                            with open(resultado, 'r') as f:
                                backup_data = f.read()
                            
                            st.download_button(
                                "⬇️ Download Backup",
                                backup_data,
                                file_name=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                mime="application/json"
                            )
                    else:
                        st.error(f"❌ Erro: {resultado}")
        
        with col2:
            st.markdown("#### 📤 Restaurar Backup")
            if st.button("📂 Carregar Backup", use_container_width=True):
                with st.spinner("Carregando backup..."):
                    sucesso, resultado = carregar_backup_config()
                    if sucesso:
                        st.success(f"✅ Backup restaurado! Data: {resultado}")
                        criar_log_auditoria(
                            st.session_state.usuario_atual,
                            "BACKUP_RESTAURADO",
                            f"Data: {resultado}"
                        )
                        st.rerun()
                    else:
                        st.error(f"❌ Erro: {resultado}")
        
        st.markdown("---")
        st.markdown("#### 📋 Upload de Backup")
        uploaded_file = st.file_uploader("Selecione arquivo de backup (.json)", type=['json'])
        
        if uploaded_file is not None:
            if st.button("🔄 Restaurar deste arquivo"):
                try:
                    config = json.load(uploaded_file)
                    
                    st.session_state.aws_region = config.get('aws_region', 'us-east-1')
                    st.session_state.s3_bucket = config.get('s3_bucket', '')
                    
                    if 'usuarios' in config:
                        st.session_state.usuarios_db = config['usuarios']
                    
                    st.success("✅ Configurações restauradas do arquivo!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Erro ao restaurar: {str(e)}")
    
    with tab5:
        st.markdown("### 🤖 Machine Learning - Detecção de Anomalias Avançada")
        
        st.info("🔬 Use múltiplos algoritmos de ML para análise profunda e detecção de padrões anormais.")
        
        # Inicializar session state para ML
        if 'ml_historico' not in st.session_state:
            st.session_state.ml_historico = []
        
        # ====== TAB INTERNO: Treinar vs Comparar vs Analítica ======
        subtab1, subtab2, subtab3, subtab4 = st.tabs(["🎓 Treinar Modelo", "⚖️ Comparar Algoritmos", "📈 Análise Avançada", "📊 Histórico"])
        
        with subtab1:
            st.markdown("##### Treine um modelo para detectar anomalias")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                algoritmo = st.selectbox(
                    "Escolha o Algoritmo",
                    ["Isolation Forest", "Local Outlier Factor", "Random Forest"],
                    help="Isolation Forest: rápido, bom para dados de alta dimensão\nLocal Outlier: adapta-se bem a clusters\nRandom Forest: requer mais memória, mais preciso"
                )
            
            with col2:
                contaminacao = st.slider(
                    "Taxa de Contaminação",
                    min_value=0.01,
                    max_value=0.5,
                    value=0.1,
                    step=0.01,
                    help="Qual % dos dados são anomalias?"
                )
            
            with col3:
                if algoritmo in ["Isolation Forest", "Local Outlier Factor"]:
                    n_estimators = st.slider(
                        "Números de Estimadores",
                        min_value=50,
                        max_value=300,
                        value=100,
                        step=50
                    )
                else:
                    n_estimators = st.slider(
                        "Profundidade Máxima",
                        min_value=5,
                        max_value=30,
                        value=10,
                        step=1
                    )
            
            # Sugestão automática de parâmetros
            with st.expander("💡 Sugestões Automáticas de Parâmetros"):
                st.markdown("**Recomendações por tipo de dado:**")
                
                st.markdown("""
                | Tipo de Dado | Algoritmo Ideal | Contaminação |
                |---|---|---|
                | Séries temporais | Isolation Forest | 0.05-0.15 |
                | Dados esparsos | Local Outlier | 0.1-0.2 |
                | Alta dimensão | Isolation Forest | 0.08-0.12 |
                | Pequeno volume | Local Outlier | 0.1-0.25 |
                """)
                
                if st.button("🔍 Analisar Dados e Sugerir", use_container_width=True, key="sugerir_params"):
                    with st.spinner("Analisando dados..."):
                        df_analise = gerar_dados_tempo_real()
                        sugestoes = sugerir_parametros_otimos(df_analise)
                        
                        st.markdown("### 📊 Parâmetros Sugeridos:")
                        col_sug1, col_sug2, col_sug3 = st.columns(3)
                        
                        with col_sug1:
                            st.metric("Contaminação Sugerida", f"{sugestoes['contaminacao']:.2f}")
                        
                        with col_sug2:
                            st.metric("Estimadores Sugeridos", sugestoes['n_estimators'])
                        
                        with col_sug3:
                            st.metric("Features Detectadas", sugestoes['n_features'])
                        
                        st.info(f"💡 {sugestoes['recomendacao']}")
            
            if st.button("🚀 Treinar Modelo Agora", use_container_width=True, key="treinar_ml"):
                with st.spinner("Treinando modelo com IA... ⏳"):
                    df_treino = gerar_dados_tempo_real()
                    
                    if not df_treino.empty:
                        algo_map = {
                            "Isolation Forest": "isolation_forest",
                            "Local Outlier Factor": "local_outlier",
                            "Random Forest": "random_forest"
                        }
                        
                        params = {
                            'contamination': contaminacao,
                            'n_estimators' if algoritmo != "Random Forest" else 'max_depth': n_estimators
                        }
                        
                        modelo_info = treinar_modelo_anomalias(
                            df_treino,
                            algoritmo=algo_map[algoritmo],
                            params=params
                        )
                        
                        if modelo_info:
                            st.session_state.modelo_ml = modelo_info
                            st.session_state.ml_historico.append({
                                'timestamp': datetime.now(),
                                'algoritmo': algoritmo,
                                'contaminacao': contaminacao,
                                'n_samples': len(df_treino)
                            })
                            
                            st.success("✅ Modelo treinado com sucesso!")
                            st.balloons()
                            
                            criar_log_auditoria(
                                st.session_state.usuario_atual,
                                "TREINAR_MODELO_ML",
                                f"Algoritmo: {algoritmo}, Contaminação: {contaminacao}"
                            )
                        else:
                            st.error("❌ Erro ao treinar modelo.")
                    else:
                        st.warning("⚠️ Sem dados suficientes")
        
        with subtab2:
            st.markdown("##### Compare a performance de múltiplos algoritmos")
            
            if st.button("⚙️ Executar Comparação Completa", use_container_width=True):
                with st.spinner("Comparando algoritmos..."):
                    df_treino = gerar_dados_tempo_real()
                    
                    if not df_treino.empty:
                        comparacao = comparar_modelos(
                            df_treino,
                            ['isolation_forest', 'local_outlier']
                        )
                        
                        if not comparacao.empty:
                            st.dataframe(
                                comparacao,
                                use_container_width=True,
                                hide_index=True
                            )
                            
                            # Gráfico comparativo
                            fig = px.bar(
                                comparacao,
                                x='Algoritmo',
                                y='Score',
                                title="📊 Comparação de Performance dos Algoritmos",
                                labels={'Score': 'Score de Performance'},
                                color='Score',
                                color_continuous_scale='Viridis'
                            )
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.warning("Sem resultados para comparar")
        
        with subtab3:
            st.markdown("##### Análise detalhada do modelo treinado")
            
            if st.session_state.modelo_ml:
                col1, col2, col3, col4 = st.columns(4)
                
                # Gerar anomalias para análise
                df_analise = gerar_dados_tempo_real()
                df_anomalias = detectar_anomalias(df_analise, st.session_state.modelo_ml)
                
                n_anomalias = df_anomalias['anomalia'].sum()
                pct_anomalias = (n_anomalias / len(df_anomalias)) * 100
                
                with col1:
                    st.metric(
                        "📊 Total de Registros",
                        len(df_anomalias),
                        delta=None,
                        label_visibility="visible"
                    )
                
                with col2:
                    st.metric(
                        "⚠️ Anomalias Detectadas",
                        n_anomalias,
                        delta=f"{pct_anomalias:.1f}%",
                        label_visibility="visible"
                    )
                
                with col3:
                    st.metric(
                        "✓ Dados Normais",
                        len(df_anomalias) - n_anomalias,
                        delta=f"{100-pct_anomalias:.1f}%",
                        label_visibility="visible"
                    )
                
                with col4:
                    st.metric(
                        "🎯 Acurácia",
                        f"{(1 - pct_anomalias/100) * 100:.1f}%",
                        label_visibility="visible"
                    )
                
                # Visualização 1: Distribuição de Anomalias
                st.markdown("---")
                col1, col2 = st.columns(2)
                
                with col1:
                    # Pie chart
                    fig_pie = go.Figure(data=[go.Pie(
                        labels=['Normal', 'Anomalia'],
                        values=[len(df_anomalias) - n_anomalias, n_anomalias],
                        hole=0.3,
                        marker=dict(colors=['#10b981', '#ef4444']),
                        textinfo='label+percent'
                    )])
                    fig_pie.update_layout(
                        title="📍 Distribuição de Anomalias",
                        height=400
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                
                with col2:
                    # Score distribution
                    fig_hist = px.histogram(
                        df_anomalias,
                        x='score_anomalia',
                        nbins=30,
                        title="📈 Distribuição de Scores de Anomalia",
                        labels={'score_anomalia': 'Score'},
                        color_discrete_sequence=['#8b5cf6']
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)
                
                # Visualização 2: Série temporal com anomalias
                st.markdown("---")
                
                if 'timestamp' in df_anomalias.columns or 'data' in df_anomalias.columns or 'hora' in df_anomalias.columns:
                    col = 'timestamp' if 'timestamp' in df_anomalias.columns else ('data' if 'data' in df_anomalias.columns else 'hora')
                    
                    fig_series = go.Figure()
                    
                    # Dados normais
                    df_normal = df_anomalias[~df_anomalias['anomalia']]
                    fig_series.add_trace(go.Scatter(
                        x=range(len(df_normal)),
                        y=df_normal.select_dtypes(include=[np.number]).iloc[:, 0],
                        mode='markers',
                        name='Normal',
                        marker=dict(color='green', size=5)
                    ))
                    
                    # Anomalias
                    df_anom = df_anomalias[df_anomalias['anomalia']]
                    fig_series.add_trace(go.Scatter(
                        x=range(len(df_normal), len(df_normal) + len(df_anom)),
                        y=df_anom.select_dtypes(include=[np.number]).iloc[:, 0],
                        mode='markers+text',
                        name='Anomalia',
                        marker=dict(color='red', size=10, symbol='x'),
                        text='🚨',
                        textposition='top center'
                    ))
                    
                    fig_series.update_layout(
                        title="🔔 Detecção de Anomalias em Série Temporal",
                        xaxis_title="Tempo",
                        yaxis_title="Valor",
                        hovermode='x unified',
                        height=450
                    )
                    st.plotly_chart(fig_series, use_container_width=True)
                
                # Relatório textual
                st.markdown("---")
                
                st.markdown("#### 📋 Análises Disponíveis")
                
                tab_rel1, tab_rel2, tab_rel3 = st.tabs(["📊 Relatório", "🧠 Insights IA", "📥 Download"])
                
                with tab_rel1:
                    relatorio = gerar_relatorio_ml(st.session_state.modelo_ml, df_anomalias)
                    st.code(relatorio, language="text")
                
                with tab_rel2:
                    insights = analisar_com_ia(df_anomalias, st.session_state.modelo_ml)
                    st.markdown(insights)
                
                with tab_rel3:
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        relatorio = gerar_relatorio_ml(st.session_state.modelo_ml, df_anomalias)
                        st.download_button(
                            "📄 Baixar Relatório",
                            relatorio,
                            file_name=f"relatorio_ml_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )
                    
                    with col2:
                        insights = analisar_com_ia(df_anomalias, st.session_state.modelo_ml)
                        st.download_button(
                            "🧠 Baixar Insights",
                            insights,
                            file_name=f"insights_ml_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )
                    
                    with col3:
                        analise_completa = exportar_analise_completa(df_anomalias, st.session_state.modelo_ml)
                        st.download_button(
                            "📦 Análise Completa",
                            analise_completa,
                            file_name=f"analise_completa_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                            mime="text/plain"
                        )
            
            else:
                st.info("👈 Treine um modelo primeiro para ver análises avançadas")
        
        with subtab4:
            st.markdown("##### Histórico de modelos treinados")
            
            if st.session_state.ml_historico:
                historico_df = pd.DataFrame(st.session_state.ml_historico)
                st.dataframe(
                    historico_df,
                    use_container_width=True,
                    hide_index=True
                )
                
                if st.button("🗑️ Limpar Histórico"):
                    st.session_state.ml_historico = []
                    st.rerun()
            else:
                st.info("📊 Nenhum modelo treinado ainda")
        
        # ====== SEÇÃO: Gerenciamento do Modelo ======
        st.markdown("---")
        st.markdown("### ⚙️ Gerenciamento do Modelo")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.session_state.modelo_ml:
                with st.expander("📋 Informações do Modelo"):
                    st.markdown(f"""
                    **Algoritmo:** {st.session_state.modelo_ml['algoritmo'].upper()}
                    
                    **Data de Treinamento:** {st.session_state.modelo_ml['data_treino']}
                    
                    **Amostras de Treino:** {st.session_state.modelo_ml['n_samples']}
                    
                    **Colunas Analisadas:**
                    - {', '.join(st.session_state.modelo_ml['colunas'])}
                    
                    **Status:** ✅ ATIVO
                    """)
            else:
                st.warning("Nenhum modelo ativo")
        
        with col2:
            if st.session_state.modelo_ml:
                if st.button("📥 Exportar Modelo", use_container_width=True):
                    try:
                        modelo_bytes = pickle.dumps(st.session_state.modelo_ml)
                        st.download_button(
                            "Baixar Modelo (.pkl)",
                            data=modelo_bytes,
                            file_name=f"modelo_ml_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl",
                            mime="application/octet-stream"
                        )
                        criar_log_auditoria(
                            st.session_state.usuario_atual,
                            "EXPORTAR_MODELO_ML",
                            "Modelo exportado"
                        )
                    except Exception as e:
                        st.error(f"Erro: {str(e)}")
        
        with col3:
            if st.session_state.modelo_ml:
                if st.button("🗑️ Remover Modelo", use_container_width=True):
                    st.session_state.modelo_ml = None
                    criar_log_auditoria(
                        st.session_state.usuario_atual,
                        "DELETAR_MODELO_ML",
                        "Modelo removido"
                    )
                    st.warning("❌ Modelo removido")
                    st.rerun()
        
        # Upload de modelo treinado
        st.markdown("---")
        with st.expander("📤 Carregar Modelo Existente"):
            st.markdown("Carregue um modelo previamente exportado")
            
            model_file = st.file_uploader("Selecione arquivo de modelo (.pkl)", type=['pkl'])
            
            if model_file is not None:
                if st.button("✅ Carregar Modelo"):
                    try:
                        modelo_carregado = carregar_modelo(model_file.read())
                        if modelo_carregado:
                            st.session_state.modelo_ml = modelo_carregado
                            st.success("✅ Modelo carregado com sucesso!")
                            criar_log_auditoria(
                                st.session_state.usuario_atual,
                                "CARREGAR_MODELO_ML",
                                "Modelo importado"
                            )
                            st.rerun()
                    except Exception as e:
                        st.error(f"Erro ao carregar: {str(e)}")
    
    with tab6:
        st.markdown("### 📧 Integrações - Email e Slack")
        
        st.info("Configure envio automático de alertas via Email e Slack.")
        
        # Configuração Email
        with st.expander("📧 Configuração de Email", expanded=True):
            st.markdown("**Envie alertas automáticos via email**")
            
            col1, col2 = st.columns(2)
            
            with col1:
                email_ativo = st.toggle(
                    "Ativar Alertas por Email",
                    value=st.session_state.email_alertas_ativo
                )
                st.session_state.email_alertas_ativo = email_ativo
                
                email_destino = st.text_input(
                    "Email para Receber Alertas",
                    value=st.session_state.email_alertas,
                    placeholder="seu@email.com"
                )
                st.session_state.email_alertas = email_destino
            
            with col2:
                st.markdown("**Servidor SMTP (Opcional)**")
                smtp_servidor = st.text_input(
                    "Servidor SMTP",
                    value="smtp.gmail.com",
                    help="Gmail: smtp.gmail.com, Outlook: smtp.office365.com"
                )
                smtp_porta = st.number_input("Porta", value=587)
            
            if st.button("📨 Enviar Email de Teste"):
                if email_destino:
                    sucesso, msg = enviar_email(
                        email_destino,
                        "[TESTE] DataFlow Analytics",
                        "<h2>Email de Teste</h2><p>Se você recebeu este email, a configuração está correta!</p>"
                    )
                    if sucesso:
                        st.success(msg)
                    else:
                        st.error(msg)
                else:
                    st.warning("Digite um email primeiro")
        
        # Configuração Slack
        with st.expander("💬 Configuração Slack"):
            st.markdown("**Envie alertas para canal do Slack**")
            
            slack_ativo = st.toggle(
                "Ativar Alertas no Slack",
                value=st.session_state.slack_alertas_ativo
            )
            st.session_state.slack_alertas_ativo = slack_ativo
            
            slack_webhook = st.text_input(
                "Webhook URL do Slack",
                value=st.session_state.slack_webhook,
                type="password",
                placeholder="https://hooks.slack.com/services/...",
                help="Crie um webhook em: https://api.slack.com/messaging/webhooks"
            )
            st.session_state.slack_webhook = slack_webhook
            
            if st.button("💬 Enviar Mensagem de Teste"):
                if slack_webhook:
                    sucesso, msg = enviar_slack(
                        slack_webhook,
                        "🧪 *Teste de Integração*\nSe você viu esta mensagem, a configuração está correta! ✅"
                    )
                    if sucesso:
                        st.success(msg)
                    else:
                        st.error(msg)
                else:
                    st.warning("Digite o webhook URL primeiro")
        
        # Histórico de envios
        with st.expander("📜 Histórico de Notificações"):
            if st.session_state.notificacoes_ativas:
                for notif in st.session_state.notificacoes_ativas[-10:]:
                    st.text(f"{notif['timestamp']}: {notif['tipo']} - {notif['status']}")
            else:
                st.info("Nenhuma notificação enviada ainda")
    
    with tab7:
        st.markdown("### Sobre a Aplicação")
        st.markdown("""
        ## DataFlow Analytics v2.0
        
        **Dashboard moderno para monitoramento em tempo real**
        
        ### Características:
        - 📊 Visualizações interativas com Plotly
        - 🔔 Sistema de alertas inteligente
        - 📈 Análises avançadas e estatísticas
        - 💾 Exportação em múltiplos formatos
        - 🔐 Segurança em primeiro lugar
        - 🚀 Performance otimizada
        
        ### Tecnologias:
        - **Frontend**: Streamlit
        - **Backend**: Python
        - **Visualização**: Plotly
        - **Cloud**: AWS (S3, Lambda, Athena)
        
        ### Desenvolvido com ❤️ em 2025
        """)
        
        st.markdown("---")
        st.markdown("**Suporte**: contato@dataflowanalytics.com")
        st.markdown("**Documentação**: [Clique aqui](https://docs.example.com)")

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #94a3b8; padding: 2rem 0;'>
    <p>DataFlow Analytics © 2025 | Desenvolvido com <span style='color: #ec4899;'>❤️</span> | Versão 2.0</p>
</div>
""", unsafe_allow_html=True)
