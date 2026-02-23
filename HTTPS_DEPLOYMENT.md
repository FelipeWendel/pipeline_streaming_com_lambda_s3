# 🔐 Configuração HTTPS para Deploy em Produção

Este guia mostra como configurar HTTPS/SSL para o dashboard DataFlow Analytics em produção.

## 📋 Opções de Deploy com HTTPS

### 1️⃣ **Streamlit Cloud (Mais Fácil)**

✅ **HTTPS automático**  
O Streamlit Cloud fornece HTTPS gratuitamente!

**Passos:**
```bash
# 1. Criar conta: https://share.streamlit.io/
# 2. Conectar ao GitHub
# 3. Deploy automático
# URL: https://seu-app.streamlit.app (HTTPS automático!)
```

---

### 2️⃣ **AWS EC2 + Nginx + Let's Encrypt**

**Passo 1: Instalar o dashboard no EC2**
```bash
# SSH no EC2
ssh -i sua-chave.pem ubuntu@seu-ip

# Instalar Python e dependências
sudo apt update
sudo apt install python3-pip nginx certbot python3-certbot-nginx

# Clonar projeto
git clone seu-repositorio
cd pipeline_streaming_com_lambda_s3

# Instalar requirements
pip3 install -r requirements.txt
```

**Passo 2: Configurar Streamlit como serviço**
```bash
# Criar arquivo de serviço
sudo nano /etc/systemd/system/streamlit.service
```

Conteúdo do arquivo:
```ini
[Unit]
Description=Streamlit Dashboard
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/pipeline_streaming_com_lambda_s3
ExecStart=/usr/local/bin/streamlit run dashboard.py --server.port 8501
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Iniciar serviço
sudo systemctl daemon-reload
sudo systemctl start streamlit
sudo systemctl enable streamlit
```

**Passo 3: Configurar Nginx como proxy reverso**
```bash
sudo nano /etc/nginx/sites-available/streamlit
```

Conteúdo:
```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Ativar site
sudo ln -s /etc/nginx/sites-available/streamlit /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**Passo 4: Obter certificado SSL (Let's Encrypt)**
```bash
# Certbot configura HTTPS automaticamente
sudo certbot --nginx -d seu-dominio.com

# Renovação automática (teste)
sudo certbot renew --dry-run
```

✅ **Pronto! Seu dashboard agora está em `https://seu-dominio.com`**

---

### 3️⃣ **Docker + Traefik (Recomendado para produção)**

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  streamlit:
    build: .
    expose:
      - 8501
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.streamlit.rule=Host(`seu-dominio.com`)"
      - "traefik.http.routers.streamlit.entrypoints=websecure"
      - "traefik.http.routers.streamlit.tls.certresolver=letsencrypt"
  
  traefik:
    image: traefik:v2.10
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - "/var/run/docker.sock:/var/run/docker.sock:ro"
      - "./traefik.yml:/etc/traefik/traefik.yml"
      - "./acme.json:/acme.json"
```

**traefik.yml:**
```yaml
entryPoints:
  web:
    address: ":80"
    http:
      redirections:
        entryPoint:
          to: websecure
          scheme: https
  
  websecure:
    address: ":443"

certificatesResolvers:
  letsencrypt:
    acme:
      email: seu@email.com
      storage: acme.json
      httpChallenge:
        entryPoint: web
```

```bash
# Deploy
touch acme.json
chmod 600 acme.json
docker-compose up -d
```

---

### 4️⃣ **Heroku com SSL**

```bash
# Login
heroku login

# Criar app
heroku create seu-app-dashboard

# Deploy
git push heroku main

# SSL automático para apps Heroku!
```

---

## 🔒 Configurações de Segurança Adicionais

### No `dashboard.py`, adicione:

```python
# No início do arquivo
st.set_page_config(
    page_title="DataFlow Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Report a bug': None,
        'Get help': None,
        'About': None
    }
)

# Forçar HTTPS em produção
if os.getenv('ENVIRONMENT') == 'production':
    if not st.get_option('server.enableCORS'):
        st.set_option('server.enableCORS', False)
```

### `config.toml` do Streamlit:

Crie `.streamlit/config.toml`:
```toml
[server]
port = 8501
enableCORS = false
enableXsrfProtection = true
maxUploadSize = 200

[browser]
gatherUsageStats = false

[security]
enableWebsocketCompression = true
```

---

## ✅ Checklist de Segurança

- [ ] HTTPS habilitado
- [ ] Certificado SSL válido
- [ ] Headers de segurança configurados
- [ ] CORS configurado
- [ ] Credenciais AWS criptografadas
- [ ] Rate limiting ativo
- [ ] Logs de auditoria habilitados
- [ ] Firewall configurado (apenas portas 80/443)
- [ ] Backup automático configurado
- [ ] 2FA ativado para usuários admin

---

## 🚀 URLs de Teste

Após configurar, teste:

```bash
# Verificar certificado SSL
curl -I https://seu-dominio.com

# Testar redirecionamento HTTP → HTTPS
curl -I http://seu-dominio.com

# Verificar headers de segurança
curl -I https://seu-dominio.com | grep -i "strict-transport"
```

---

## 📞 Suporte

Documentação oficial Streamlit: https://docs.streamlit.io/streamlit-cloud/get-started/deploy-an-app

Let's Encrypt: https://letsencrypt.org/getting-started/

Certbot: https://certbot.eff.org/

---

**Desenvolvido com ❤️ para produção segura**
