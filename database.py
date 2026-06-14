import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

_db: Client = None


def get_db() -> Client:
    """
    Retorna uma instância do cliente Supabase.
    Usa o padrão singleton para reutilizar a conexão.
    """
    global _db

    if _db is None:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")

        if not url or not key:
            raise EnvironmentError(
                "Variáveis de ambiente SUPABASE_URL e SUPABASE_KEY são obrigatórias. "
                "Copie o arquivo .env.example para .env e preencha os valores."
            )

        _db = create_client(url, key)

    return _db
