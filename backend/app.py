# import json
# import logging
# import os
# import uuid
# import urllib.parse
# import puremagic as magic
# from dotenv import load_dotenv
# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from flask_limiter import Limiter
# from flask_limiter.util import get_remote_address
# from werkzeug.utils import secure_filename
# from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
# import mysql.connector

# load_dotenv()

# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s [%(levelname)s] %(message)s",
# )
# logger = logging.getLogger(__name__)

# app = Flask(__name__)

# raw_origins = os.getenv("ALLOWED_ORIGINS", "https://zetryx-teste.netlify.app,http://localhost:5173")
# origins_list = [origin.strip().rstrip('/') for origin in raw_origins.split(",") if origin.strip()]

# for default_origin in ["https://zetryx-teste.netlify.app", "http://localhost:5173"]:
#     if default_origin not in origins_list:
#         origins_list.append(default_origin)

# CORS(
#     app,
#     resources={r"/*": {"origins": origins_list}},
#     supports_credentials=True,
#     allow_headers=["Content-Type", "Authorization", "Access-Control-Allow-Headers", "Origin"],
#     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
# )

# @app.before_request
# def handle_preflight():
#     if request.method == "OPTIONS":
#         origin = request.headers.get("Origin")
#         response = app.make_default_options_response()
        
#         if origin and origin in origins_list:
#             response.headers["Access-Control-Allow-Origin"] = origin
#         else:
#             response.headers["Access-Control-Allow-Origin"] = origins_list[0]
            
#         response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
#         response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
#         response.headers["Access-Control-Allow-Credentials"] = "true"
#         return response, 200
    
# limiter = Limiter(
#     get_remote_address,
#     app=app,
#     default_limits=[],
#     storage_uri="memory://",
# )

# def _get_db_port():
#     port_val = os.getenv("MYSQLPORT") or os.getenv("DB_PORT", "3306")
#     try:
#         return int(port_val)
#     except (TypeError, ValueError):
#         return 3306


# def _split_host_port(host_str, fallback_port):
#     if host_str and ":" in str(host_str):
#         h, _, p = str(host_str).rpartition(":")
#         try:
#             return h, int(p)
#         except ValueError:
#             return host_str, int(fallback_port)
#     return host_str, int(fallback_port)


# raw_host = os.getenv("DB_HOST") or os.getenv("MYSQLHOST")

# if not raw_host and (os.getenv("MYSQL_URL") or os.getenv("DATABASE_URL")):
#     mysql_url = os.getenv("MYSQL_URL") or os.getenv("DATABASE_URL")
#     url = urllib.parse.urlparse(mysql_url)
#     host, port = _split_host_port(url.hostname, url.port or 3306)
#     user = url.username
#     password = url.password
#     database = url.path.lstrip("/") if url.path else "railway"
# else:
#     raw_host = raw_host or "localhost"
#     host, port = _split_host_port(raw_host, _get_db_port())
#     user = os.getenv("DB_USER") or os.getenv("MYSQLUSER", "root")
#     password = os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD", "")
#     database = os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE", "railway")

# DB_CONFIG = {
#     "host": str(host) if host else "localhost",
#     "port": int(port) if port else 3306,
#     "user": str(user) if user else "root",
#     "password": str(password) if password else "",
#     "database": str(database) if database else "railway",
#     "charset": "utf8mb4",
# }

# logger.info(
#     "DB_CONFIG resolvido -> host=%s port=%s database=%s",
#     DB_CONFIG["host"], DB_CONFIG["port"], DB_CONFIG["database"]
# )

# UPLOAD_FOLDER = os.getenv(
#     "UPLOAD_FOLDER",
#     os.path.join(os.path.expanduser("~"), "uploads"),
# )
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_MB", "5"))
# app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_SIZE_MB * 1024 * 1024  

# ALLOWED_MIME_TYPES = {
#     "pdf":  "application/pdf",
#     "jpg":  "image/jpeg",
#     "jpeg": "image/jpeg",
#     "png":  "image/png",
# }


# def allowed_file(filename: str) -> bool:
#     return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_MIME_TYPES


# def allowed_content(file_stream, extension: str) -> bool:
#     header = file_stream.read(2048)
#     file_stream.seek(0)  
#     detected_mime = magic.from_buffer(header, mime=True)
#     expected_mime = ALLOWED_MIME_TYPES.get(extension)
#     return detected_mime == expected_mime


# def get_db():
#     return mysql.connector.connect(**DB_CONFIG)


# @app.errorhandler(404)
# def handle_404_error(e):
#     origin = request.headers.get('Origin')
#     allowed_origin = origin if origin in origins_list else origins_list[0]
#     response = jsonify({"success": False, "error": "Rota não encontrada (404)."})
#     response.headers.add('Access-Control-Allow-Origin', allowed_origin)
#     return response, 404

# @app.errorhandler(413)
# @app.errorhandler(RequestEntityTooLarge)
# def handle_large_file(e):
#     origin = request.headers.get('Origin')
#     allowed_origin = origin if origin in origins_list else origins_list[0]
#     response = jsonify({"success": False, "error": f"O tamanho dos arquivos excede o limite de {MAX_UPLOAD_SIZE_MB}MB."})
#     response.headers.add('Access-Control-Allow-Origin', allowed_origin)
#     return response, 413

# @app.errorhandler(Exception)
# def handle_unexpected_error(e):
#     logger.error("Erro não tratado no servidor: %s", e, exc_info=True)
#     origin = request.headers.get('Origin')
#     allowed_origin = origin if origin in origins_list else origins_list[0]
    
#     code = 500
#     msg = str(e)
#     if isinstance(e, HTTPException):
#         code = e.code
#         msg = e.description

#     response = jsonify({"success": False, "error": f"Erro interno do servidor: {msg}"})
#     response.headers.add('Access-Control-Allow-Origin', allowed_origin)
#     return response, code

# @app.before_request
# def handle_preflight():
#     if request.method == "OPTIONS":
#         origin = request.headers.get("Origin")
#         response = app.make_default_options_response()
#         if origin in origins_list:
#             response.headers["Access-Control-Allow-Origin"] = origin
#         else:
#             response.headers["Access-Control-Allow-Origin"] = origins_list[0]
#         response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
#         response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
#         response.headers["Access-Control-Allow-Credentials"] = "true"
#         return response, 200

# def _str(value, max_len: int = 255) -> str | None:
#     if value is None:
#         return None
#     val = str(value).strip()
#     return val[:max_len] if val else None


# def _date_safe(value):
#     if not value or not str(value).strip():
#         return None
#     return str(value).strip()


# def _int_safe(value, default: int = 0) -> int:
#     try:
#         return int(value)
#     except (TypeError, ValueError):
#         return default


# def _float_safe(value, default: float = 0.0) -> float:
#     try:
#         return float(value)
#     except (TypeError, ValueError):
#         return default


# def _bool_form(value: str | None) -> int:
#     return 1 if value == "sim" else 0


# def _resolver_banco(cursor, codigo, nome_outro=None):
#     if not codigo or codigo == "outro":
#         nome = _str(nome_outro) or "Outro banco"
#         cursor.execute(
#             "SELECT id_bancoOf FROM Banco_Oficiais WHERE nome_instituicao = %s", (nome,)
#         )
#         row = cursor.fetchone()
#         if row:
#             return row[0]
#         cursor.execute(
#             "INSERT INTO Banco_Oficiais (codigo_bacen, nome_instituicao) VALUES (%s, %s)",
#             ("000", nome),
#         )
#         return cursor.lastrowid

#     cursor.execute(
#         "SELECT id_bancoOf FROM Banco_Oficiais WHERE codigo_bacen = %s", (codigo,)
#     )
#     row = cursor.fetchone()
#     return row[0] if row else 1


# def _mapear_qtd_disciplinas(valor: str) -> int:
#     mapa = {"uma": 1, "duas": 2, "mais_duas": 3, "tcc": 0, "estagio": 0}
#     return mapa.get(valor, 1)


# @app.route('/')
# def home():
#     return jsonify({"status": "ok", "message": "API Zetryx rodando no Railway!"}), 200

# @app.route('/api/inscricao', methods=['GET', 'POST', 'OPTIONS'])
# def inscricao():
#     origin = request.headers.get('Origin')
#     allowed_origin = origin if origin in origins_list else origins_list[0]

#     if request.method == 'OPTIONS':
#         response = jsonify({"status": "ok"})
#         response.headers.add("Access-Control-Allow-Origin", allowed_origin)
#         response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
#         response.headers.add("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
#         return response, 200

#     if request.method == 'GET':
#         return jsonify({"message": "Endpoint de inscrição ativo. Envie os dados via POST."}), 200

#     conn = None
#     cursor = None
#     try:
#         required_fields = ["matricula", "nome", "cpf", "email"]
#         missing = [f for f in required_fields if not request.form.get(f)]
#         if missing:
#             return jsonify({"success": False, "error": f"Campos obrigatórios ausentes: {missing}"}), 400

#         conn = get_db()
#         cursor = conn.cursor()

#         # 1. PARTICIPANTE
#         modalidade = _str(request.form.get("auxilio", "permanencia"))

#         cursor.execute("""
#             INSERT INTO Participante
#               (matricula, nome_completo, cpf, data_nascimento,
#                email, telefone, estado_civil, modalidade_auxilio)
#             VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
#         """, (
#             _str(request.form.get("matricula"), 20),
#             _str(request.form.get("nome"), 150),
#             _str(request.form.get("cpf", "").replace(".", "").replace("-", ""), 11),
#             _date_safe(request.form.get("dataNascimento")),
#             _str(request.form.get("email"), 150),
#             _str(request.form.get("telefone"), 20),
#             _str(request.form.get("estadoCivil"), 30),
#             modalidade,
#         ))
#         id_participante = cursor.lastrowid

#         # 2. ENDEREÇO
#         cursor.execute("""
#             INSERT INTO Endereco_participante
#               (id_participante, rua, numero, bairro, cidade,
#                ponto_referencia, cep, complemento)
#             VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
#         """, (
#             id_participante,
#             _str(request.form.get("rua")),
#             _str(request.form.get("numero"), 10),
#             _str(request.form.get("bairro")),
#             _str(request.form.get("cidade")),
#             _str(request.form.get("pontoReferencia")),
#             _str(request.form.get("cep", "").replace("-", ""), 8),
#             _str(request.form.get("complemento")),
#         ))

#         # 3. PERFIL / DECLARAÇÃO
#         cursor.execute("""
#             INSERT INTO perfil_declaracao
#               (id_participante, lei_cotas, possui_deficiencia,
#                origem_quilombola, estrangeiro)
#             VALUES (%s, %s, %s, %s, %s)
#         """, (
#             id_participante,
#             _bool_form(request.form.get("leiCotas")),
#             _bool_form(request.form.get("pcd")),
#             _bool_form(request.form.get("origemTradicional")),
#             _bool_form(request.form.get("estrangeiroRefugiado")),
#         ))

#         # 4. PERFIL REQUISITOS
#         renda_bruta = _float_safe(request.form.get("rendaBruta"))
#         qtd_pessoas = max(1, _int_safe(request.form.get("qtdPessoas"), 1))
#         renda_pc    = round(renda_bruta / qtd_pessoas, 2)

#         cursor.execute("""
#             INSERT INTO Perfil_requisitos (id_participante, escolaridade, renda_per_capita)
#             VALUES (%s, %s, %s)
#         """, (id_participante, _str(request.form.get("tipoEscola"), 50), renda_pc))

#         # 5. DADOS SOCIOECONÔMICOS
#         cursor.execute("""
#             INSERT INTO Dados_Socioeconomicos
#               (id_participante, tipo_moradia, mora_em,
#                renda_bruta_total_familiar, quantidade_pessoas_casa)
#             VALUES (%s, %s, %s, %s, %s)
#         """, (
#             id_participante,
#             _str(request.form.get("tipoMoradia"), 50),
#             _str(request.form.get("zonaResidencia"), 50),
#             renda_bruta,
#             qtd_pessoas,
#         ))
#         id_socio = cursor.lastrowid

#         # 6. BENEFÍCIOS
#         tipos_bolsa = _str(request.form.get("tipoBolsa", ""))
#         recebe = _bool_form(request.form.get("recebeAuxilio"))

#         cursor.execute("""
#             INSERT INTO Participante_Beneficios
#               (id_socio, recebe_auxilio_bolsa, nome_beneficio,
#                beneficiario_bolsa_familia_cadunico, recebe_bpc)
#             VALUES (%s, %s, %s, %s, %s)
#         """, (
#             id_socio,
#             recebe,
#             tipos_bolsa if recebe else None,
#             _bool_form(request.form.get("bolsaFamilia")),
#             _bool_form(request.form.get("beneficioBpc")),
#         ))

#         # 7. DADOS BANCÁRIOS
#         banco_codigo = request.form.get("nomeBanco")
#         id_banco_of  = _resolver_banco(cursor, banco_codigo, request.form.get("bancoOutro"))

#         cursor.execute("""
#             INSERT INTO Dados_Bancarios
#               (id_participante, id_bancoOf, possui_conta,
#                tipo_conta, variacao_poupanca, numero_conta, agencia)
#             VALUES (%s, %s, %s, %s, %s, %s, %s)
#         """, (
#             id_participante,
#             id_banco_of,
#             _bool_form(request.form.get("possuiConta")),
#             _str(request.form.get("tipoConta"), 30),
#             _str(request.form.get("variacaoPoupanca"), 10),
#             _str(request.form.get("numeroConta"), 20),
#             _str(request.form.get("numeroAgencia"), 10),
#         ))

#         # 8. CURSO
#         nome_curso = _str(request.form.get("cursoSuperior", ""))
#         if nome_curso == "outro":
#             nome_curso = _str(request.form.get("cursoSuperiorOutro", "Outro"))

#         cursor.execute("""
#             INSERT INTO Curso (id_participante, nome_curso, tipo_curso)
#             VALUES (%s, %s, %s)
#         """, (id_participante, nome_curso, "Superior"))
#         id_curso = cursor.lastrowid

#         # 9. MATRÍCULA
#         qtd_disciplinas = _mapear_qtd_disciplinas(request.form.get("qtdDisciplinas", ""))

#         cursor.execute("""
#             INSERT INTO Matricula
#               (id_participante, id_curso, data_matricula, qtd_disciplinas_matriculadas)
#             VALUES (%s, %s, CURDATE(), %s)
#         """, (id_participante, id_curso, qtd_disciplinas))

#         # 10. MEMBROS DA FAMÍLIA
#         membros_raw = request.form.get("membros", "[]")
#         try:
#             membros = json.loads(membros_raw)
#             if not isinstance(membros, list):
#                 raise ValueError("membros deve ser uma lista")
#         except (json.JSONDecodeError, ValueError):
#             return jsonify({"success": False, "error": "Campo 'membros' inválido"}), 400

#         for m in membros:
#             cursor.execute("""
#                 INSERT INTO Membros_Familia
#                   (id_participante, nome, parentesco, data_nascimento)
#                 VALUES (%s, %s, %s, %s)
#             """, (
#                 id_participante,
#                 _str(m.get("nome"), 150),
#                 _str(m.get("parentesco"), 50),
#                 _date_safe(m.get("dataNascimento")),
#             ))
#             id_membro = cursor.lastrowid

#             cursor.execute("""
#                 INSERT INTO Membro_Profissional (id_membro, profissao, vinculo_empregaticio)
#                 VALUES (%s, %s, %s)
#             """, (id_membro, _str(m.get("profissao")), _str(m.get("vinculo"), 50)))

#             cursor.execute("""
#                 INSERT INTO Membro_Renda (id_membro, renda_mensal)
#                 VALUES (%s, %s)
#             """, (id_membro, _float_safe(m.get("renda"))))

#             cursor.execute("""
#                 INSERT INTO Membro_Saude (id_membro, possui_deficiencia, possui_doenca_cronica)
#                 VALUES (%s, %s, %s)
#             """, (
#                 id_membro,
#                 1 if m.get("possuiDeficiencia") else 0,
#                 1 if m.get("possuiDoencaCronica") else 0,
#             ))

#         # 11. DOCUMENTOS
#         arquivos = request.files.getlist("documentos")
#         for arquivo in arquivos:
#             if not arquivo or not arquivo.filename:
#                 continue
#             ext = arquivo.filename.rsplit(".", 1)[-1].lower() if "." in arquivo.filename else ""
#             if not allowed_file(arquivo.filename):
#                 logger.warning("Upload recusado (extensão): %s", arquivo.filename)
#                 continue
#             if not allowed_content(arquivo.stream, ext):
#                 logger.warning("Upload recusado (conteúdo): %s", arquivo.filename)
#                 continue

#             filename = f"{id_participante}_{uuid.uuid4().hex}.{ext}"
#             filepath = os.path.join(UPLOAD_FOLDER, secure_filename(filename))
#             arquivo.save(filepath)

#             cursor.execute("""
#                 INSERT INTO Pdf_Participante
#                   (id_participante, url_imagemDocumento, titulo_do_pdf)
#                 VALUES (%s, %s, %s)
#             """, (id_participante, filepath, secure_filename(arquivo.filename)))

#         conn.commit()
#         return jsonify({"success": True, "id_participante": id_participante}), 201

#     except mysql.connector.IntegrityError as e:
#         if conn:
#             conn.rollback()
#         if e.errno == 1062:
#             return jsonify({"success": False, "error": "Matrícula ou CPF já cadastrado."}), 409
#         logger.error("Erro de integridade: %s", e, exc_info=True)
#         return jsonify({"success": False, "error": f"Erro de integridade nos dados: {e}"}), 400

#     except Exception as e:
#         if conn:
#             conn.rollback()
#         logger.error("Erro na inscrição: %s", e, exc_info=True)
#         raise e

#     finally:
#         if cursor:
#             cursor.close()
#         if conn:
#             conn.close()
  
# @app.route("/api/health", methods=["GET"])
# def health():
#     try:
#         conn = get_db()
#         conn.close()
#         return jsonify({"status": "ok", "db": "conectado"}), 200
#     except Exception as e:
#         logger.error("Health check falhou: %s", e)
#         return jsonify({"status": "erro", "db": f"falha na conexão: {str(e)}"}), 500


# if __name__ == '__main__':
#     port = int(os.environ.get('PORT', 5000))
#     debug = os.environ.get('FLASK_DEBUG', 'False').lower() in ['true', '1', 't']
#     app.run(host='0.0.0.0', port=port, debug=debug)
import json
import logging
import os
import uuid
import urllib.parse
import puremagic as magic
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.utils import secure_filename
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
import mysql.connector

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

raw_origins = os.getenv("ALLOWED_ORIGINS", "")
origins_list = [o.strip().rstrip("/") for o in raw_origins.split(",") if o.strip()]
if "http://localhost:5173" not in origins_list:
    origins_list.append("http://localhost:5173")

CORS(
    app,
    resources={r"/*": {"origins": origins_list}},
    supports_credentials=True,
    allow_headers=["Content-Type", "Authorization", "Access-Control-Allow-Headers", "Origin"],
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
)

def _get_db_port():
    port_val = os.getenv("MYSQLPORT") or os.getenv("DB_PORT", "3306")
    try:
        return int(port_val)
    except (TypeError, ValueError):
        return 3306


def _split_host_port(host_str, fallback_port):
    if host_str and ":" in str(host_str):
        h, _, p = str(host_str).rpartition(":")
        try:
            return h, int(p)
        except ValueError:
            return host_str, int(fallback_port)
    return host_str, int(fallback_port)


raw_host = os.getenv("DB_HOST") or os.getenv("MYSQLHOST")

if not raw_host and (os.getenv("MYSQL_URL") or os.getenv("DATABASE_URL")):
    mysql_url = os.getenv("MYSQL_URL") or os.getenv("DATABASE_URL")
    url = urllib.parse.urlparse(mysql_url)
    host, port = _split_host_port(url.hostname, url.port or 3306)
    user = url.username
    password = url.password
    database = url.path.lstrip("/") if url.path else "Sistema_zetryx"
else:
    raw_host = raw_host or "localhost"
    host, port = _split_host_port(raw_host, _get_db_port())
    user = os.getenv("DB_USER") or os.getenv("MYSQLUSER", "root")
    password = os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD", "")
    database = os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE", "Sistema_zetryx")

DB_CONFIG = {
    "host": str(host) if host else "localhost",
    "port": int(port) if port else 3306,
    "user": str(user) if user else "root",
    "password": str(password) if password else "",
    "database": str(database) if database else "Sistema_zetryx",
    "charset": "utf8mb4",
}

# TLS: o TiDB Cloud exige conexão criptografada. Ligado automaticamente para
# hosts remotos; desligue com DB_SSL=false se o seu banco não usar TLS.
_default_ssl = "false" if DB_CONFIG["host"] in ("localhost", "127.0.0.1") else "true"
if os.getenv("DB_SSL", _default_ssl).lower() in ("1", "true", "t", "yes"):
    DB_CONFIG["ssl_ca"] = os.getenv("DB_SSL_CA", "/etc/ssl/certs/ca-certificates.crt")
    DB_CONFIG["ssl_verify_cert"] = True

logger.info(
    "DB_CONFIG resolvido -> host=%s port=%s database=%s",
    DB_CONFIG["host"], DB_CONFIG["port"], DB_CONFIG["database"]
)

UPLOAD_FOLDER = os.getenv(
    "UPLOAD_FOLDER",
    os.path.join(os.path.expanduser("~"), "uploads"),
)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_MB", "5"))
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_SIZE_MB * 1024 * 1024  

ALLOWED_MIME_TYPES = {
    "pdf":  "application/pdf",
    "jpg":  "image/jpeg",
    "jpeg": "image/jpeg",
    "png":  "image/png",
}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_MIME_TYPES


def allowed_content(file_stream, extension: str) -> bool:
    header = file_stream.read(2048)
    file_stream.seek(0)  
    try:
        detected_mime = magic.from_string(header, mime=True)
    except magic.PureError:
        return False
    expected_mime = ALLOWED_MIME_TYPES.get(extension)
    return detected_mime == expected_mime


def get_db():
    return mysql.connector.connect(**DB_CONFIG)


@app.errorhandler(404)
def handle_404_error(e):
    origin = request.headers.get('Origin')
    allowed_origin = origin if origin in origins_list else origins_list[0]
    response = jsonify({"success": False, "error": "Rota não encontrada (404)."})
    response.headers.add('Access-Control-Allow-Origin', allowed_origin)
    return response, 404

@app.errorhandler(413)
@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(e):
    origin = request.headers.get('Origin')
    allowed_origin = origin if origin in origins_list else origins_list[0]
    response = jsonify({"success": False, "error": f"O tamanho dos arquivos excede o limite de {MAX_UPLOAD_SIZE_MB}MB."})
    response.headers.add('Access-Control-Allow-Origin', allowed_origin)
    return response, 413

@app.errorhandler(Exception)
def handle_unexpected_error(e):
    logger.error("Erro não tratado no servidor: %s", e, exc_info=True)
    origin = request.headers.get('Origin')
    allowed_origin = origin if origin in origins_list else origins_list[0]
    
    code = 500
    msg = str(e)
    if isinstance(e, HTTPException):
        code = e.code
        msg = e.description

    response = jsonify({"success": False, "error": f"Erro interno do servidor: {msg}"})
    response.headers.add('Access-Control-Allow-Origin', allowed_origin)
    return response, code

@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        origin = request.headers.get("Origin")
        response = app.make_default_options_response()
        if origin in origins_list:
            response.headers["Access-Control-Allow-Origin"] = origin
        else:
            response.headers["Access-Control-Allow-Origin"] = origins_list[0]
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response, 200

def _str(value, max_len: int = 255) -> str | None:
    if value is None:
        return None
    val = str(value).strip()
    return val[:max_len] if val else None


def _date_safe(value):
    if not value or not str(value).strip():
        return None
    return str(value).strip()


def _int_safe(value, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _float_safe(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _bool_form(value: str | None) -> int:
    return 1 if value == "sim" else 0


def _resolver_banco(cursor, codigo, nome_outro=None):
    if not codigo or codigo == "outro":
        nome = _str(nome_outro) or "Outro banco"
        cursor.execute(
            "SELECT id_bancoOf FROM Banco_Oficiais WHERE nome_instituicao = %s", (nome,)
        )
        row = cursor.fetchone()
        if row:
            return row[0]
        cursor.execute(
            "INSERT INTO Banco_Oficiais (codigo_bacen, nome_instituicao) VALUES (%s, %s)",
            ("000", nome),
        )
        return cursor.lastrowid

    cursor.execute(
        "SELECT id_bancoOf FROM Banco_Oficiais WHERE codigo_bacen = %s", (codigo,)
    )
    row = cursor.fetchone()
    return row[0] if row else 1


def _mapear_qtd_disciplinas(valor: str) -> int:
    mapa = {"uma": 1, "duas": 2, "mais_duas": 3, "tcc": 0, "estagio": 0}
    return mapa.get(valor, 1)


@app.route('/')
def home():
    return jsonify({"status": "ok", "message": "API Zetryx rodando!"}), 200

@app.route('/api/inscricao', methods=['GET', 'POST', 'OPTIONS'])
def inscricao():
    origin = request.headers.get('Origin')
    allowed_origin = origin if origin in origins_list else origins_list[0]

    if request.method == 'OPTIONS':
        response = jsonify({"status": "ok"})
        response.headers.add("Access-Control-Allow-Origin", allowed_origin)
        response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
        response.headers.add("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        return response, 200

    if request.method == 'GET':
        return jsonify({"message": "Endpoint de inscrição ativo. Envie os dados via POST."}), 200

    conn = None
    cursor = None
    try:
        required_fields = ["matricula", "nome", "cpf", "email"]
        missing = [f for f in required_fields if not request.form.get(f)]
        if missing:
            return jsonify({"success": False, "error": f"Campos obrigatórios ausentes: {missing}"}), 400

        conn = get_db()
        cursor = conn.cursor()

        # 1. PARTICIPANTE
        modalidade = _str(request.form.get("auxilio", "permanencia"))

        cursor.execute("""
            INSERT INTO Participante
              (matricula, nome_completo, cpf, data_nascimento,
               email, telefone, estado_civil, modalidade_auxilio)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            _str(request.form.get("matricula"), 20),
            _str(request.form.get("nome"), 150),
            _str(request.form.get("cpf", "").replace(".", "").replace("-", ""), 11),
            _date_safe(request.form.get("dataNascimento")),
            _str(request.form.get("email"), 150),
            _str(request.form.get("telefone"), 20),
            _str(request.form.get("estadoCivil"), 30),
            modalidade,
        ))
        id_participante = cursor.lastrowid

        # 2. ENDEREÇO
        cursor.execute("""
            INSERT INTO Endereco_participante
              (id_participante, rua, numero, bairro, cidade,
               ponto_referencia, cep, complemento)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            id_participante,
            _str(request.form.get("rua")),
            _str(request.form.get("numero"), 10),
            _str(request.form.get("bairro")),
            _str(request.form.get("cidade")),
            _str(request.form.get("pontoReferencia")),
            _str(request.form.get("cep", "").replace("-", ""), 8),
            _str(request.form.get("complemento")),
        ))

        # 3. PERFIL / DECLARAÇÃO
        cursor.execute("""
            INSERT INTO perfil_declaracao
              (id_participante, lei_cotas, possui_deficiencia,
               origem_quilombola, estrangeiro)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            id_participante,
            _bool_form(request.form.get("leiCotas")),
            _bool_form(request.form.get("pcd")),
            _bool_form(request.form.get("origemTradicional")),
            _bool_form(request.form.get("estrangeiroRefugiado")),
        ))

        # 4. PERFIL REQUISITOS
        renda_bruta = _float_safe(request.form.get("rendaBruta"))
        qtd_pessoas = max(1, _int_safe(request.form.get("qtdPessoas"), 1))
        renda_pc    = round(renda_bruta / qtd_pessoas, 2)

        cursor.execute("""
            INSERT INTO Perfil_requisitos (id_participante, escolaridade, renda_per_capita)
            VALUES (%s, %s, %s)
        """, (id_participante, _str(request.form.get("tipoEscola"), 50), renda_pc))

        # 5. DADOS SOCIOECONÔMICOS
        cursor.execute("""
            INSERT INTO Dados_Socioeconomicos
              (id_participante, tipo_moradia, mora_em,
               renda_bruta_total_familiar, quantidade_pessoas_casa)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            id_participante,
            _str(request.form.get("tipoMoradia"), 50),
            _str(request.form.get("zonaResidencia"), 50),
            renda_bruta,
            qtd_pessoas,
        ))
        id_socio = cursor.lastrowid

        # 6. BENEFÍCIOS
        tipos_bolsa = _str(request.form.get("tipoBolsa", ""))
        recebe = _bool_form(request.form.get("recebeAuxilio"))

        cursor.execute("""
            INSERT INTO Participante_Beneficios
              (id_socio, recebe_auxilio_bolsa, nome_beneficio,
               beneficiario_bolsa_familia_cadunico, recebe_bpc)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            id_socio,
            recebe,
            tipos_bolsa if recebe else None,
            _bool_form(request.form.get("bolsaFamilia")),
            _bool_form(request.form.get("beneficioBpc")),
        ))

        # 7. DADOS BANCÁRIOS
        banco_codigo = request.form.get("nomeBanco")
        id_banco_of  = _resolver_banco(cursor, banco_codigo, request.form.get("bancoOutro"))

        cursor.execute("""
            INSERT INTO Dados_Bancarios
              (id_participante, id_bancoOf, possui_conta,
               tipo_conta, variacao_poupanca, numero_conta, agencia)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            id_participante,
            id_banco_of,
            _bool_form(request.form.get("possuiConta")),
            _str(request.form.get("tipoConta"), 30),
            _str(request.form.get("variacaoPoupanca"), 10),
            _str(request.form.get("numeroConta"), 20),
            _str(request.form.get("numeroAgencia"), 10),
        ))

        # 8. CURSO
        nome_curso = _str(request.form.get("cursoSuperior", ""))
        if nome_curso == "outro":
            nome_curso = _str(request.form.get("cursoSuperiorOutro", "Outro"))

        cursor.execute("""
            INSERT INTO Curso (id_participante, nome_curso, tipo_curso)
            VALUES (%s, %s, %s)
        """, (id_participante, nome_curso, "Superior"))
        id_curso = cursor.lastrowid

        # 9. MATRÍCULA
        qtd_disciplinas = _mapear_qtd_disciplinas(request.form.get("qtdDisciplinas", ""))

        cursor.execute("""
            INSERT INTO Matricula
              (id_participante, id_curso, data_matricula, qtd_disciplinas_matriculadas)
            VALUES (%s, %s, CURDATE(), %s)
        """, (id_participante, id_curso, qtd_disciplinas))

        # 10. MEMBROS DA FAMÍLIA
        membros_raw = request.form.get("membros", "[]")
        try:
            membros = json.loads(membros_raw)
            if not isinstance(membros, list):
                raise ValueError("membros deve ser uma lista")
        except (json.JSONDecodeError, ValueError):
            return jsonify({"success": False, "error": "Campo 'membros' inválido"}), 400

        for m in membros:
            cursor.execute("""
                INSERT INTO Membros_Familia
                  (id_participante, nome, parentesco, data_nascimento)
                VALUES (%s, %s, %s, %s)
            """, (
                id_participante,
                _str(m.get("nome"), 150),
                _str(m.get("parentesco"), 50),
                _date_safe(m.get("dataNascimento")),
            ))
            id_membro = cursor.lastrowid

            cursor.execute("""
                INSERT INTO Membro_Profissional (id_membro, profissao, vinculo_empregaticio)
                VALUES (%s, %s, %s)
            """, (id_membro, _str(m.get("profissao")), _str(m.get("vinculo"), 50)))

            cursor.execute("""
                INSERT INTO Membro_Renda (id_membro, renda_mensal)
                VALUES (%s, %s)
            """, (id_membro, _float_safe(m.get("renda"))))

            cursor.execute("""
                INSERT INTO Membro_Saude (id_membro, possui_deficiencia, possui_doenca_cronica)
                VALUES (%s, %s, %s)
            """, (
                id_membro,
                1 if m.get("possuiDeficiencia") else 0,
                1 if m.get("possuiDoencaCronica") else 0,
            ))

        # 11. DOCUMENTOS
        arquivos = request.files.getlist("documentos")
        for arquivo in arquivos:
            if not arquivo or not arquivo.filename:
                continue
            ext = arquivo.filename.rsplit(".", 1)[-1].lower() if "." in arquivo.filename else ""
            if not allowed_file(arquivo.filename):
                logger.warning("Upload recusado (extensão): %s", arquivo.filename)
                continue
            if not allowed_content(arquivo.stream, ext):
                logger.warning("Upload recusado (conteúdo): %s", arquivo.filename)
                continue

            filename = f"{id_participante}_{uuid.uuid4().hex}.{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, secure_filename(filename))
            arquivo.save(filepath)

            cursor.execute("""
                INSERT INTO Pdf_Participante
                  (id_participante, url_imagemDocumento, titulo_do_pdf)
                VALUES (%s, %s, %s)
            """, (id_participante, filepath, secure_filename(arquivo.filename)))

        conn.commit()
        return jsonify({"success": True, "id_participante": id_participante}), 201

    except mysql.connector.IntegrityError as e:
        if conn:
            conn.rollback()
        if e.errno == 1062:
            return jsonify({"success": False, "error": "Matrícula ou CPF já cadastrado."}), 409
        logger.error("Erro de integridade: %s", e, exc_info=True)
        return jsonify({"success": False, "error": f"Erro de integridade nos dados: {e}"}), 400

    except Exception as e:
        if conn:
            conn.rollback()
        logger.error("Erro na inscrição: %s", e, exc_info=True)
        raise e

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
  
@app.route("/api/health", methods=["GET"])
def health():
    try:
        conn = get_db()
        conn.close()
        return jsonify({"status": "ok", "db": "conectado"}), 200
    except Exception as e:
        logger.error("Health check falhou: %s", e)
        return jsonify({"status": "erro", "db": f"falha na conexão: {str(e)}"}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() in ['true', '1', 't']
    app.run(host='0.0.0.0', port=port, debug=debug)