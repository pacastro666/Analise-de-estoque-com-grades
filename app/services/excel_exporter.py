"""
Serviço para exportar análises para Excel formatado
"""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from typing import Optional
from datetime import datetime

from app.services.data_processor import DataProcessor


class ExcelExporter:
    """Exporta análises para arquivos Excel formatados"""
    
    def __init__(self, processor: DataProcessor):
        """
        Inicializa o exportador
        
        Args:
            processor: Instância de DataProcessor
        """
        self.processor = processor
    
    def export_full_analysis(self, filter_text: str = "", output_path: str = "analise_completa.xlsx") -> str:
        """
        Exporta análise completa para Excel com múltiplas abas
        
        Args:
            filter_text: Texto para filtrar por descrição (opcional)
            output_path: Caminho do arquivo de saída
        
        Returns:
            Caminho do arquivo gerado
        """
        # Coleta todos os dados
        comparacao_grade = self.processor.compare_by_grade(filter_text)
        items_completo = self.processor.compare_item_by_item(filter_text)
        items_com_dif = self.processor.get_items_with_differences(filter_text)
        metrics = self.processor.get_summary_metrics(filter_text)
        
        # Prepara dados para Excel
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # 1. Resumo Geral
            resumo_data = {
                'Métrica': [
                    'Total Estoque',
                    'Total Contagem',
                    'Diferença Total',
                    'Itens na Contagem',
                    'Itens no Estoque',
                    'Itens em Ambos',
                    'Itens com Diferenças',
                    'Apenas no Estoque',
                    'Apenas na Contagem',
                    'Acuracidade (%)'
                ],
                'Valor': [
                    f"{metrics['total_estoque']:,.0f}",
                    f"{metrics['total_contagem']:,.0f}",
                    f"{metrics['total_diferenca']:,.0f}",
                    metrics['num_itens_contagem'],
                    metrics['num_itens_estoque'],
                    metrics['em_ambos'],
                    metrics['items_com_diferenca'],
                    metrics['apenas_estoque'],
                    metrics['apenas_contagem'],
                    f"{metrics['acuracidade']:.2f}%"
                ]
            }
            df_resumo = pd.DataFrame(resumo_data)
            df_resumo.to_excel(writer, sheet_name='Resumo Geral', index=False)
            
            # 2. Resumo por Grade
            df_grade = pd.DataFrame(comparacao_grade['comparacao_por_grade'])
            df_grade.to_excel(writer, sheet_name='Resumo por Grade', index=False)
            
            # 3. Análise Completa (item a item)
            items_completo_clean = items_completo.drop(columns=['STATUS']).copy()
            items_completo_clean.to_excel(writer, sheet_name='Análise Completa', index=False)
            
            # 4. Itens com Diferenças
            if len(items_com_dif) > 0:
                items_com_dif_clean = items_com_dif.drop(columns=['STATUS']).copy()
                items_com_dif_clean.to_excel(writer, sheet_name='Itens com Diferenças', index=False)
            else:
                pd.DataFrame({'Mensagem': ['Nenhum item com diferenças encontrado']}).to_excel(
                    writer, sheet_name='Itens com Diferenças', index=False
                )
            
            # 5. Apenas no Estoque
            apenas_estoque = items_completo[items_completo['STATUS'] == 'right_only'].copy()
            if len(apenas_estoque) > 0:
                apenas_estoque_clean = apenas_estoque.drop(columns=['STATUS']).copy()
                apenas_estoque_clean.to_excel(writer, sheet_name='Apenas no Estoque', index=False)
            else:
                pd.DataFrame({'Mensagem': ['Nenhum item apenas no estoque']}).to_excel(
                    writer, sheet_name='Apenas no Estoque', index=False
                )
            
            # 6. Apenas na Contagem
            apenas_contagem = items_completo[items_completo['STATUS'] == 'left_only'].copy()
            if len(apenas_contagem) > 0:
                apenas_contagem_clean = apenas_contagem.drop(columns=['STATUS']).copy()
                apenas_contagem_clean.to_excel(writer, sheet_name='Apenas na Contagem', index=False)
            else:
                pd.DataFrame({'Mensagem': ['Nenhum item apenas na contagem']}).to_excel(
                    writer, sheet_name='Apenas na Contagem', index=False
                )
        
        # Formata o arquivo Excel
        self._format_excel_file(output_path, filter_text)
        
        return output_path
    
    def _format_excel_file(self, file_path: str, filter_text: str):
        """
        Formata o arquivo Excel com cores e estilos
        
        Args:
            file_path: Caminho do arquivo Excel
            filter_text: Texto do filtro aplicado
        """
        wb = load_workbook(file_path)
        
        # Estilos
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Formata cabeçalho
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border
            
            # Ajusta largura das colunas
            for column in ws.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Aplica bordas nas células com dados
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
                for cell in row:
                    cell.border = border
                    if cell.row > 1:  # Não centraliza dados, só cabeçalho
                        cell.alignment = Alignment(horizontal='left', vertical='center')
            
            # Congela primeira linha
            ws.freeze_panes = 'A2'
        
        wb.save(file_path)

