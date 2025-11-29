"""
Sistema de Análise de Estoque
Aplicação Flask para comparar contagem física com estoque geral
"""
from flask import Flask, render_template, request, jsonify, send_file, session
import os
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime

from app.services.data_processor import DataProcessor
from app.services.chart_generator import ChartGenerator
from app.services.excel_exporter import ExcelExporter

# Caminho base do projeto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'app', 'templates')

app = Flask(__name__, template_folder=TEMPLATE_DIR)
app.secret_key = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size

# Extensões permitidas
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

# Garante que a pasta uploads existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """Verifica se o arquivo tem extensão permitida"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Página principal - upload de arquivos"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_files():
    """Endpoint para upload de arquivos Excel"""
    try:
        if 'contagem' not in request.files or 'estoque' not in request.files:
            return jsonify({'error': 'Ambos os arquivos (contagem e estoque) são obrigatórios'}), 400
        
        contagem_file = request.files['contagem']
        estoque_file = request.files['estoque']
        
        if contagem_file.filename == '' or estoque_file.filename == '':
            return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
        
        if not (allowed_file(contagem_file.filename) and allowed_file(estoque_file.filename)):
            return jsonify({'error': 'Apenas arquivos Excel (.xlsx, .xls) são permitidos'}), 400
        
        # Gera IDs únicos para os arquivos
        session_id = str(uuid.uuid4())
        
        contagem_filename = secure_filename(f"{session_id}_contagem_{contagem_file.filename}")
        estoque_filename = secure_filename(f"{session_id}_estoque_{estoque_file.filename}")
        
        contagem_path = os.path.join(app.config['UPLOAD_FOLDER'], contagem_filename)
        estoque_path = os.path.join(app.config['UPLOAD_FOLDER'], estoque_filename)
        
        # Salva os arquivos
        contagem_file.save(contagem_path)
        estoque_file.save(estoque_path)
        
        # Armazena os caminhos na sessão
        session['contagem_path'] = contagem_path
        session['estoque_path'] = estoque_path
        session['session_id'] = session_id
        
        return jsonify({
            'success': True,
            'message': 'Arquivos enviados com sucesso',
            'session_id': session_id
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao processar upload: {str(e)}'}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    """Endpoint para realizar análise dos dados"""
    try:
        # Verifica se os arquivos foram enviados
        if 'contagem_path' not in session or 'estoque_path' not in session:
            return jsonify({'error': 'Por favor, faça upload dos arquivos primeiro'}), 400
        
        contagem_path = session['contagem_path']
        estoque_path = session['estoque_path']
        
        # Verifica se os arquivos existem
        if not os.path.exists(contagem_path) or not os.path.exists(estoque_path):
            return jsonify({'error': 'Arquivos não encontrados. Por favor, faça upload novamente'}), 404
        
        # Obtém filtro (opcional)
        data = request.get_json() or {}
        filter_text = data.get('filter', '').strip()
        
        # Processa os dados
        processor = DataProcessor(contagem_path, estoque_path)
        processor.load_data()
        
        # Realiza comparações
        comparacao_grade = processor.compare_by_grade(filter_text)
        metrics = processor.get_summary_metrics(filter_text)
        
        # Gera dados para gráficos
        chart_gen = ChartGenerator()
        grade_chart = chart_gen.generate_grade_comparison_chart(comparacao_grade)
        diff_chart = chart_gen.generate_differences_chart(comparacao_grade)
        pie_chart = chart_gen.generate_summary_pie_chart(metrics)
        total_chart = chart_gen.generate_total_comparison_chart(comparacao_grade)
        
        # Prepara dados para a tabela de itens com diferenças
        items_com_dif = processor.get_items_with_differences(filter_text)
        items_table = items_com_dif.head(100).to_dict('records')  # Limita a 100 itens
        
        return jsonify({
            'success': True,
            'comparacao_grade': comparacao_grade,
            'metrics': metrics,
            'charts': {
                'grade_comparison': grade_chart,
                'differences': diff_chart,
                'pie': pie_chart,
                'total': total_chart
            },
            'items_table': items_table,
            'filter_applied': filter_text
        })
    
    except Exception as e:
        return jsonify({'error': f'Erro ao analisar dados: {str(e)}'}), 500


@app.route('/export', methods=['POST'])
def export_excel():
    """Endpoint para exportar análise para Excel"""
    try:
        # Verifica se os arquivos foram enviados
        if 'contagem_path' not in session or 'estoque_path' not in session:
            return jsonify({'error': 'Por favor, faça upload dos arquivos primeiro'}), 400
        
        contagem_path = session['contagem_path']
        estoque_path = session['estoque_path']
        
        if not os.path.exists(contagem_path) or not os.path.exists(estoque_path):
            return jsonify({'error': 'Arquivos não encontrados'}), 404
        
        # Obtém filtro (opcional)
        data = request.get_json() or {}
        filter_text = data.get('filter', '').strip()
        
        # Processa e exporta
        processor = DataProcessor(contagem_path, estoque_path)
        processor.load_data()
        
        exporter = ExcelExporter(processor)
        
        # Gera nome do arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filter_suffix = f"_{filter_text.replace(' ', '_')}" if filter_text else ""
        filename = f"analise_estoque{filter_suffix}_{timestamp}.xlsx"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        exporter.export_full_analysis(filter_text, output_path)
        
        return send_file(
            output_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    
    except Exception as e:
        return jsonify({'error': f'Erro ao exportar: {str(e)}'}), 500


@app.route('/dashboard')
def dashboard():
    """Página do dashboard de análise"""
    return render_template('dashboard.html')


@app.route('/clear', methods=['POST'])
def clear_session():
    """Limpa a sessão e arquivos temporários"""
    try:
        session_id = session.get('session_id')
        
        if session_id:
            # Remove arquivos da sessão
            for filename in os.listdir(app.config['UPLOAD_FOLDER']):
                if filename.startswith(session_id):
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    try:
                        os.remove(file_path)
                    except:
                        pass
        
        session.clear()
        return jsonify({'success': True, 'message': 'Sessão limpa com sucesso'})
    
    except Exception as e:
        return jsonify({'error': f'Erro ao limpar sessão: {str(e)}'}), 500


if __name__ == '__main__':
    # Limpa arquivos antigos na inicialização
    try:
        for filename in os.listdir(app.config['UPLOAD_FOLDER']):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            # Remove arquivos com mais de 1 hora
            if os.path.getmtime(file_path) < (datetime.now().timestamp() - 3600):
                try:
                    os.remove(file_path)
                except:
                    pass
    except:
        pass
    
    app.run(debug=True, host='0.0.0.0', port=5000)

