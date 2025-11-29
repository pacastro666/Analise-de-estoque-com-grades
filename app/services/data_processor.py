"""
Serviço para processamento e comparação de dados entre contagem e estoque geral
"""
import pandas as pd
from typing import Dict, List, Tuple, Optional


class DataProcessor:
    """Processa e compara dados de contagem e estoque geral"""
    
    # Colunas de grade (tamanhos)
    GRADE_COLS = ['N33', 'N34', 'N35', 'N36', 'N37', 'N38', 'N39', 
                  'N40', 'N41', 'N42', 'N43', 'N44', 'N45', 'N46', 'N47']
    
    def __init__(self, contagem_path: str, estoque_path: str):
        """
        Inicializa o processador com os caminhos dos arquivos
        
        Args:
            contagem_path: Caminho do arquivo de contagem
            estoque_path: Caminho do arquivo de estoque geral
        """
        self.contagem_path = contagem_path
        self.estoque_path = estoque_path
        self.contagem_df = None
        self.estoque_df = None
        
    def load_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Carrega os dados dos arquivos Excel"""
        try:
            self.contagem_df = pd.read_excel(self.contagem_path)
            self.estoque_df = pd.read_excel(self.estoque_path)
            
            # Normaliza colunas de grade (remove espaços, converte para string)
            for df in [self.contagem_df, self.estoque_df]:
                for col in self.GRADE_COLS:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                
                # Cria código único concatenando ITEM + REFERENCIA (remove N se houver)
                if 'ITEM' in df.columns and 'REFERENCIA' in df.columns:
                    # Converte para string e remove espaços
                    item_str = df['ITEM'].astype(str).str.strip().str.replace('nan', '')
                    ref_str = df['REFERENCIA'].astype(str).str.strip().str.replace('nan', '')
                    # Remove "N" do início da referência se houver (case insensitive)
                    ref_clean = ref_str.str.replace('^[Nn]', '', regex=True).str.strip()
                    # Concatena ITEM + REFERENCIA (sem separador)
                    df['CODIGO'] = item_str + ref_clean
            
            return self.contagem_df, self.estoque_df
        except Exception as e:
            raise Exception(f"Erro ao carregar dados: {str(e)}")
    
    def filter_by_description(self, df: pd.DataFrame, filter_text: str = "") -> pd.DataFrame:
        """
        Filtra DataFrame por descrição
        
        Args:
            df: DataFrame a filtrar
            filter_text: Texto para filtrar na coluna DESCRICAO (case insensitive)
        
        Returns:
            DataFrame filtrado
        """
        if not filter_text or filter_text.strip() == "":
            return df.copy()
        
        mask = df['DESCRICAO'].astype(str).str.upper().str.contains(
            filter_text.upper().strip(), na=False
        )
        return df[mask].copy()
    
    def compare_by_grade(self, filter_text: str = "") -> Dict:
        """
        Compara contagem e estoque por grade (tamanhos N33-N47)
        
        Args:
            filter_text: Texto para filtrar por descrição (opcional)
        
        Returns:
            Dicionário com resultados da comparação
        """
        if self.contagem_df is None or self.estoque_df is None:
            self.load_data()
        
        # Aplica filtro se fornecido
        contagem_filtrada = self.filter_by_description(self.contagem_df, filter_text)
        estoque_filtrado = self.filter_by_description(self.estoque_df, filter_text)
        
        # Soma por grade
        soma_contagem = {}
        soma_estoque = {}
        
        for grade in self.GRADE_COLS:
            if grade in contagem_filtrada.columns:
                soma_contagem[grade] = float(contagem_filtrada[grade].sum())
            else:
                soma_contagem[grade] = 0.0
                
            if grade in estoque_filtrado.columns:
                soma_estoque[grade] = float(estoque_filtrado[grade].sum())
            else:
                soma_estoque[grade] = 0.0
        
        # Calcula diferenças
        diferencas = {}
        for grade in self.GRADE_COLS:
            diferencas[grade] = soma_contagem[grade] - soma_estoque[grade]
        
        # Totais
        total_contagem = sum(soma_contagem.values())
        total_estoque = sum(soma_estoque.values())
        total_diferenca = total_contagem - total_estoque
        
        # Contagem de itens
        num_itens_contagem = len(contagem_filtrada)
        num_itens_estoque = len(estoque_filtrado)
        
        # Monta DataFrame de comparação
        comparacao_df = pd.DataFrame({
            'GRADE': self.GRADE_COLS,
            'ESTOQUE': [soma_estoque[g] for g in self.GRADE_COLS],
            'CONTAGEM': [soma_contagem[g] for g in self.GRADE_COLS],
            'DIFERENCA': [diferencas[g] for g in self.GRADE_COLS]
        })
        
        return {
            'comparacao_por_grade': comparacao_df.to_dict('records'),
            'total_estoque': float(total_estoque),
            'total_contagem': float(total_contagem),
            'total_diferenca': float(total_diferenca),
            'num_itens_contagem': int(num_itens_contagem),
            'num_itens_estoque': int(num_itens_estoque),
            'soma_estoque': soma_estoque,
            'soma_contagem': soma_contagem,
            'diferencas': diferencas,
            'filter_applied': filter_text
        }
    
    def _expand_by_grade(self, df: pd.DataFrame, source: str) -> pd.DataFrame:
        """
        Expande DataFrame criando uma linha para cada ITEM + GRADE
        
        Args:
            df: DataFrame com colunas de grade (N33, N34, etc.)
            source: Nome da fonte ('contagem' ou 'estoque')
        
        Returns:
            DataFrame expandido com uma linha por ITEM + GRADE
        """
        linhas = []
        
        for _, row in df.iterrows():
            item = row.get('ITEM', '')
            referencia = row.get('REFERENCIA', '')
            descricao = row.get('DESCRICAO', '')
            
            # Para cada grade, cria uma linha (inclui zeros para comparação completa)
            for grade in self.GRADE_COLS:
                quantidade = 0.0
                if grade in row.index:
                    quantidade = float(pd.to_numeric(row[grade], errors='coerce') or 0)
                
                # Inclui todas as combinações ITEM + GRADE (mesmo com zero)
                linhas.append({
                    'ITEM': item,
                    'GRADE': grade,
                    'REFERENCIA': referencia,
                    'DESCRICAO': descricao,
                    'QUANTIDADE': quantidade
                })
        
        return pd.DataFrame(linhas)
    
    def compare_item_by_item(self, filter_text: str = "") -> pd.DataFrame:
        """
        Compara item a item entre contagem e estoque por ITEM + GRADE
        
        Args:
            filter_text: Texto para filtrar por descrição (opcional)
        
        Returns:
            DataFrame com comparação item a item por ITEM + GRADE
        """
        if self.contagem_df is None or self.estoque_df is None:
            self.load_data()
        
        # Aplica filtro
        contagem_filtrada = self.filter_by_description(self.contagem_df, filter_text)
        estoque_filtrado = self.filter_by_description(self.estoque_df, filter_text)
        
        # Expande dados criando uma linha para cada ITEM + GRADE
        contagem_expandida = self._expand_by_grade(contagem_filtrada, 'contagem')
        estoque_expandido = self._expand_by_grade(estoque_filtrado, 'estoque')
        
        # Faz merge usando ITEM + GRADE como chave
        merge_df = pd.merge(
            contagem_expandida,
            estoque_expandido,
            on=['ITEM', 'GRADE'],
            how='outer',
            suffixes=('_contagem', '_estoque'),
            indicator=True
        )
        
        # Preenche NaN
        merge_df['QUANTIDADE_contagem'] = merge_df['QUANTIDADE_contagem'].fillna(0)
        merge_df['QUANTIDADE_estoque'] = merge_df['QUANTIDADE_estoque'].fillna(0)
        
        # Monta resultado
        linhas = []
        for _, row in merge_df.iterrows():
            quantidade_cont = float(row.get('QUANTIDADE_contagem', 0) or 0)
            quantidade_est = float(row.get('QUANTIDADE_estoque', 0) or 0)
            diferenca = quantidade_cont - quantidade_est
            
            descricao = row.get('DESCRICAO_contagem') or row.get('DESCRICAO_estoque') or ''
            referencia = row.get('REFERENCIA_contagem') or row.get('REFERENCIA_estoque') or ''
            
            linhas.append({
                'ITEM': row['ITEM'],
                'GRADE': row['GRADE'],
                'REFERENCIA': referencia,
                'DESCRICAO': descricao,
                'QUANTIDADE_ESTOQUE': quantidade_est,
                'QUANTIDADE_CONTAGEM': quantidade_cont,
                'DIFERENCA': diferenca,
                'STATUS': row['_merge']
            })
        
        resultado_df = pd.DataFrame(linhas)
        
        return resultado_df
    
    def get_items_with_differences(self, filter_text: str = "") -> pd.DataFrame:
        """
        Retorna apenas itens que têm diferenças entre contagem e estoque por ITEM + GRADE
        
        Args:
            filter_text: Texto para filtrar por descrição (opcional)
        
        Returns:
            DataFrame com itens que têm diferenças (ITEM + GRADE)
        """
        df = self.compare_item_by_item(filter_text)
        df_dif = df[df['DIFERENCA'] != 0].copy()
        df_dif = df_dif.sort_values('DIFERENCA', key=abs, ascending=False)
        return df_dif
    
    def get_summary_metrics(self, filter_text: str = "") -> Dict:
        """
        Retorna métricas resumidas da análise
        
        Args:
            filter_text: Texto para filtrar por descrição (opcional)
        
        Returns:
            Dicionário com métricas
        """
        comp_grade = self.compare_by_grade(filter_text)
        items_df = self.compare_item_by_item(filter_text)
        
        # Itens com diferenças
        items_com_diferenca = len(items_df[items_df['DIFERENCA'] != 0])
        
        # Itens apenas no estoque
        apenas_estoque = len(items_df[items_df['STATUS'] == 'right_only'])
        
        # Itens apenas na contagem
        apenas_contagem = len(items_df[items_df['STATUS'] == 'left_only'])
        
        # Itens em ambos
        em_ambos = len(items_df[items_df['STATUS'] == 'both'])
        
        # Acuracidade (percentual de itens sem diferença)
        if em_ambos > 0:
            acuracidade = ((em_ambos - items_com_diferenca) / em_ambos) * 100
        else:
            acuracidade = 0
        
        return {
            'total_estoque': comp_grade['total_estoque'],
            'total_contagem': comp_grade['total_contagem'],
            'total_diferenca': comp_grade['total_diferenca'],
            'num_itens_contagem': comp_grade['num_itens_contagem'],
            'num_itens_estoque': comp_grade['num_itens_estoque'],
            'items_com_diferenca': int(items_com_diferenca),
            'apenas_estoque': int(apenas_estoque),
            'apenas_contagem': int(apenas_contagem),
            'em_ambos': int(em_ambos),
            'acuracidade': float(acuracidade)
        }

