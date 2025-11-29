# Sistema de Análise de Estoque

Sistema web desenvolvido em Python/Flask para análise e comparação de diferenças entre contagem física e estoque geral, com suporte a análise por item e por grade (tamanhos N33-N47).

## 📋 Funcionalidades

- ✅ Upload de arquivos Excel (contagem e estoque geral)
- ✅ Comparação por grade (tamanhos N33-N47)
- ✅ Comparação item a item
- ✅ Filtro por descrição (ex: "bota pvc")
- ✅ Dashboard interativo com 4 gráficos dinâmicos
- ✅ Tabela de itens com diferenças (busca e ordenação)
- ✅ Exportação para Excel formatado com múltiplas abas
- ✅ Métricas de acuracidade e resumo

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Passo a Passo

1. **Clone ou baixe o projeto**

2. **Crie um ambiente virtual (recomendado)**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instale as dependências**

```bash
pip install -r requirements.txt
```

4. **Execute o sistema**

```bash
python app.py
```

5. **Acesse no navegador**

```
http://localhost:5000
```

## 📖 Como Usar

### 1. Upload de Arquivos

- Acesse a página inicial
- Faça upload do arquivo de **Contagem** (Excel)
- Faça upload do arquivo de **Estoque Geral** (Excel)
- Clique em "Enviar Arquivos"

### 2. Análise

- Você será redirecionado para o dashboard
- Opcionalmente, digite um filtro por descrição (ex: "bota pvc")
- Clique em "Analisar"

### 3. Visualização

O dashboard exibe:

- **Cards de Métricas**: Totais, diferenças, acuracidade, etc.
- **Gráfico de Comparação por Grade**: Estoque vs Contagem por tamanho
- **Gráfico de Diferenças**: Diferenças por grade (positivas/negativas)
- **Gráfico de Status**: Distribuição de itens (em ambos, apenas estoque, etc.)
- **Gráfico de Totais**: Comparação geral
- **Tabela de Itens**: Itens com diferenças (busca e ordenação)

### 4. Exportação

- Clique em "Exportar Excel" para baixar relatório completo
- O arquivo Excel contém 6 abas:
  1. Resumo Geral
  2. Resumo por Grade
  3. Análise Completa
  4. Itens com Diferenças
  5. Apenas no Estoque
  6. Apenas na Contagem

## 📁 Estrutura do Projeto

```
sistema-analise-estoque/
├── app/
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_processor.py    # Processamento e comparação de dados
│   │   ├── chart_generator.py   # Geração de dados para gráficos
│   │   └── excel_exporter.py    # Exportação para Excel
│   └── templates/
│       ├── index.html           # Página de upload
│       └── dashboard.html       # Dashboard de análise
├── uploads/                     # Arquivos temporários
├── app.py                       # Aplicação Flask principal
├── requirements.txt             # Dependências
└── README.md                    # Este arquivo
```

## 📊 Formato dos Arquivos Excel

### Contagem.xlsx
Deve conter as colunas:
- `ITEM`: Código do item
- `REFERENCIA`: Referência do produto
- `DESCRICAO`: Descrição do produto
- `N33` a `N47`: Quantidades por tamanho
- `total`: Total geral (opcional)

### Estoque Geral.xlsx
Deve conter as colunas:
- `ITEM`: Código do item
- `REFERENCIA`: Referência do produto
- `DESCRICAO`: Descrição do produto
- `N33` a `N47`: Quantidades por tamanho
- Outras colunas adicionais são ignoradas

## 🔧 Configuração

### Porta do Servidor

Para alterar a porta, edite a última linha de `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5000)  # Mude a porta aqui
```

### Tamanho Máximo de Upload

O limite padrão é 10MB. Para alterar, edite em `app.py`:

```python
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # Mude aqui (em bytes)
```

## 🐛 Solução de Problemas

### Erro ao instalar dependências

- Certifique-se de estar usando Python 3.8+
- Tente atualizar o pip: `python -m pip install --upgrade pip`

### Erro "Arquivos não encontrados"

- Certifique-se de fazer upload dos arquivos antes de analisar
- Verifique se os arquivos têm as colunas obrigatórias

### Erro ao processar arquivos

- Verifique se os arquivos são Excel válidos (.xlsx ou .xls)
- Certifique-se de que as colunas obrigatórias existem (ITEM, REFERENCIA, DESCRICAO)
- Verifique se não há caracteres especiais inválidos nos nomes dos arquivos

## 📝 Notas

- Os arquivos enviados são temporários e são limpos automaticamente
- Para análises grandes, pode levar alguns segundos para processar
- O sistema considera apenas as grades N33 a N47 para comparação

## 🛠️ Tecnologias Utilizadas

- **Flask**: Framework web
- **Pandas**: Processamento de dados
- **OpenPyXL**: Manipulação de arquivos Excel
- **Chart.js**: Gráficos interativos
- **DataTables**: Tabelas com busca e ordenação
- **Bootstrap 5**: Interface responsiva

## 📄 Licença

Este projeto é de uso livre para fins educacionais e comerciais.

## 👤 Suporte

Para dúvidas ou problemas:
1. Verifique a seção "Solução de Problemas"
2. Revise os logs do console
3. Entre em contato com o desenvolvedor

---

Desenvolvido com ❤️ usando Flask, Bootstrap e Chart.js

