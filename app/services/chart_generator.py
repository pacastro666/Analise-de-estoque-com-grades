"""
Serviço para gerar dados formatados para gráficos
"""
from typing import Dict, List


class ChartGenerator:
    """Gera dados formatados para gráficos Chart.js"""
    
    @staticmethod
    def generate_grade_comparison_chart(comparacao_data: Dict) -> Dict:
        """
        Gera dados para gráfico de comparação por grade
        
        Args:
            comparacao_data: Dados retornados por DataProcessor.compare_by_grade()
        
        Returns:
            Dicionário com dados formatados para Chart.js
        """
        grades = comparacao_data['comparacao_por_grade']
        
        labels = [item['GRADE'] for item in grades]
        estoque_data = [item['ESTOQUE'] for item in grades]
        contagem_data = [item['CONTAGEM'] for item in grades]
        diferencas_data = [item['DIFERENCA'] for item in grades]
        
        return {
            'labels': labels,
            'datasets': [
                {
                    'label': 'Estoque',
                    'data': estoque_data,
                    'backgroundColor': 'rgba(54, 162, 235, 0.5)',
                    'borderColor': 'rgba(54, 162, 235, 1)',
                    'borderWidth': 1
                },
                {
                    'label': 'Contagem',
                    'data': contagem_data,
                    'backgroundColor': 'rgba(75, 192, 192, 0.5)',
                    'borderColor': 'rgba(75, 192, 192, 1)',
                    'borderWidth': 1
                }
            ]
        }
    
    @staticmethod
    def generate_differences_chart(comparacao_data: Dict) -> Dict:
        """
        Gera dados para gráfico de diferenças por grade
        
        Args:
            comparacao_data: Dados retornados por DataProcessor.compare_by_grade()
        
        Returns:
            Dicionário com dados formatados para Chart.js
        """
        grades = comparacao_data['comparacao_por_grade']
        
        labels = [item['GRADE'] for item in grades]
        diferencas_data = [item['DIFERENCA'] for item in grades]
        
        # Cores baseadas em positivo/negativo
        colors = [
            'rgba(75, 192, 192, 0.5)' if d >= 0 else 'rgba(255, 99, 132, 0.5)'
            for d in diferencas_data
        ]
        border_colors = [
            'rgba(75, 192, 192, 1)' if d >= 0 else 'rgba(255, 99, 132, 1)'
            for d in diferencas_data
        ]
        
        return {
            'labels': labels,
            'datasets': [
                {
                    'label': 'Diferença (Contagem - Estoque)',
                    'data': diferencas_data,
                    'backgroundColor': colors,
                    'borderColor': border_colors,
                    'borderWidth': 1
                }
            ]
        }
    
    @staticmethod
    def generate_summary_pie_chart(metrics: Dict) -> Dict:
        """
        Gera dados para gráfico de pizza com resumo de status dos itens
        
        Args:
            metrics: Dados retornados por DataProcessor.get_summary_metrics()
        
        Returns:
            Dicionário com dados formatados para Chart.js
        """
        labels = [
            'Em ambos (sem diferença)',
            'Em ambos (com diferença)',
            'Apenas no estoque',
            'Apenas na contagem'
        ]
        
        em_ambos_sem_diff = metrics['em_ambos'] - metrics['items_com_diferenca']
        
        data = [
            max(0, em_ambos_sem_diff),
            metrics['items_com_diferenca'],
            metrics['apenas_estoque'],
            metrics['apenas_contagem']
        ]
        
        colors = [
            'rgba(75, 192, 192, 0.8)',
            'rgba(255, 159, 64, 0.8)',
            'rgba(153, 102, 255, 0.8)',
            'rgba(255, 99, 132, 0.8)'
        ]
        
        return {
            'labels': labels,
            'datasets': [
                {
                    'data': data,
                    'backgroundColor': colors,
                    'borderColor': 'rgba(255, 255, 255, 1)',
                    'borderWidth': 2
                }
            ]
        }
    
    @staticmethod
    def generate_total_comparison_chart(comparacao_data: Dict) -> Dict:
        """
        Gera dados para gráfico de comparação de totais
        
        Args:
            comparacao_data: Dados retornados por DataProcessor.compare_by_grade()
        
        Returns:
            Dicionário com dados formatados para Chart.js
        """
        return {
            'labels': ['Estoque', 'Contagem'],
            'datasets': [
                {
                    'label': 'Quantidade Total',
                    'data': [
                        comparacao_data['total_estoque'],
                        comparacao_data['total_contagem']
                    ],
                    'backgroundColor': [
                        'rgba(54, 162, 235, 0.5)',
                        'rgba(75, 192, 192, 0.5)'
                    ],
                    'borderColor': [
                        'rgba(54, 162, 235, 1)',
                        'rgba(75, 192, 192, 1)'
                    ],
                    'borderWidth': 2
                }
            ]
        }

