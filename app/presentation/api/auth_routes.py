from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.application.auth_use_cases import AuthUseCases, CreateAccountInput
from app.domain.entities import User
from app.presentation.api.dependencies import get_auth_use_cases, verificar_token
from app.presentation.schemas import LoginSchema, UsuarioSchema


auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/")
async def home():
    return {"mensagem": "Voce acessou a rota ndsjndajd", "autenticado": False}


@auth_router.post("/criar_conta")
async def criar_conta(
    usuario_schema: UsuarioSchema,
    use_cases: AuthUseCases = Depends(get_auth_use_cases),
):
    use_cases.create_account(
        CreateAccountInput(
            nome=usuario_schema.nome,
            email=usuario_schema.email,
            senha=usuario_schema.senha,
            telefone=usuario_schema.telefone,
            ativo=usuario_schema.ativo,
            admin=usuario_schema.admin,
        )
    )
    return {"mensagem": f"usuario cadastrado com sucesso {usuario_schema.email}"}


@auth_router.post("/login")
async def login(
    login_schema: LoginSchema,
    use_cases: AuthUseCases = Depends(get_auth_use_cases),
):
    return use_cases.login(login_schema.email, login_schema.senha)


@auth_router.post("/login-form")
async def login_form(
    dados_formulario: OAuth2PasswordRequestForm = Depends(),
    use_cases: AuthUseCases = Depends(get_auth_use_cases),
):
    return use_cases.login_form(dados_formulario.username, dados_formulario.password)


@auth_router.get("/refresh")
async def use_refresh_token(
    usuario: User = Depends(verificar_token),
    use_cases: AuthUseCases = Depends(get_auth_use_cases),
):
    return use_cases.refresh_access_token(usuario)
