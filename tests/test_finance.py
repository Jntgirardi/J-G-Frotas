import unittest
from datetime import date
from application.services import FinanceService
from infrastructure.db import db
from app import app
from domain.entities import Caminhao, Viagem, Manutencao
from infrastructure.repositories import CaminhaoRepository, ViagemRepository, ManutencaoRepository

class TestFinanceReportFilter(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.app_context = app.app_context()
        self.app_context.push()
        
        # Limpa dados existentes para isolamento do teste
        from infrastructure.models import ViagemModel, ManutencaoModel, CaminhaoModel
        ViagemModel.query.delete()
        ManutencaoModel.query.delete()
        CaminhaoModel.query.delete()
        db.session.commit()

        self.caminhao_repo = CaminhaoRepository()
        self.viagem_repo = ViagemRepository()
        self.manutencao_repo = ManutencaoRepository()
        self.finance_service = FinanceService()

        # Cadastra caminhão de teste
        c = self.caminhao_repo.save(Caminhao(placa="ABC1234", modelo="Volvo FH", ano=2022))

        # Viagem em Maio 2026
        self.viagem_repo.save(Viagem(
            caminhao_id=c.id, origem="SP", destino="RJ",
            data=date(2026, 5, 10), data_chegada=date(2026, 5, 12),
            valor_frete=5000.0, custo_combustivel=1000.0
        ))

        # Viagem em Julho 2026
        self.viagem_repo.save(Viagem(
            caminhao_id=c.id, origem="RJ", destino="BH",
            data=date(2026, 7, 15), data_chegada=date(2026, 7, 16),
            valor_frete=8000.0, custo_combustivel=1500.0
        ))

        # Manutenção em Maio 2026
        self.manutencao_repo.save(Manutencao(
            caminhao_id=c.id, descricao="Troca de óleo", custo=500.0,
            data=date(2026, 5, 15)
        ))

    def tearDown(self):
        db.session.rollback()
        db.session.remove()
        self.app_context.pop()

    def test_filter_by_specific_month(self):
        # Filtra Maio 2026
        relatorio_maio = self.finance_service.get_financial_report_data(
            start_date=date(2026, 5, 1),
            end_date=date(2026, 5, 31)
        )
        self.assertEqual(relatorio_maio['receitas_totais'], 5000.0)
        self.assertEqual(relatorio_maio['diesel_total'], 1000.0)
        self.assertEqual(relatorio_maio['manutencao_total'], 500.0)
        self.assertEqual(relatorio_maio['despesas_totais'], 1500.0)
        self.assertEqual(relatorio_maio['saldo_geral'], 3500.0)

    def test_filter_all_time(self):
        # Histórico completo
        relatorio_tudo = self.finance_service.get_financial_report_data()
        self.assertEqual(relatorio_tudo['receitas_totais'], 13000.0)
        self.assertEqual(relatorio_tudo['diesel_total'], 2500.0)
        self.assertEqual(relatorio_tudo['manutencao_total'], 500.0)
        self.assertEqual(relatorio_tudo['saldo_geral'], 10000.0)

if __name__ == '__main__':
    unittest.main()
