import os
from app import app, db, auth_service

def init_clean_database_with_user():
    print("Limpando banco de dados e criando apenas a conta inicial...")
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        # Cria conta de administrador pré-configurada
        auth_service.register('jonathas', '1234')

        print("\n" + "="*50)
        print("Banco de dados pronto para a gravação!")
        print("Conta de acesso criada:")
        print("   - Usuário: jonathas")
        print("   - Senha:   1234")
        print("Frota, Viagens e Manutenções estão ZERADOS para você cadastrar no vídeo.")
        print("="*50)

if __name__ == '__main__':
    init_clean_database_with_user()


