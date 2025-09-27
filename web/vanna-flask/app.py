from dotenv import load_dotenv
load_dotenv()

from functools import wraps
from flask import Flask, jsonify, Response, request, redirect, url_for
import flask
import os
import sys
from cache import MemoryCache

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.core.vanna_app import VannaZhipuAI
from config.config import vanna_config

app = Flask(__name__, static_url_path='')

# SETUP
cache = MemoryCache()

# 初始化Vanna应用
try:
    vn = VannaZhipuAI(vanna_config)
    print("Vanna应用初始化成功")
except Exception as e:
    print(f"Vanna应用初始化失败: {e}")
    vn = None

# NO NEED TO CHANGE ANYTHING BELOW THIS LINE
def requires_cache(fields):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            id = request.args.get('id')

            if id is None:
                return jsonify({"type": "error", "error": "No id provided"})
            
            for field in fields:
                if cache.get(id=id, field=field) is None:
                    return jsonify({"type": "error", "error": f"No {field} found"})
            
            field_values = {field: cache.get(id=id, field=field) for field in fields}
            
            # Add the id to the field_values
            field_values['id'] = id

            return f(*args, **field_values, **kwargs)
        return decorated
    return decorator

@app.route('/api/v0/generate_questions', methods=['GET'])
def generate_questions():
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    try:
        questions = vn.llm.generate_questions(vn.db.get_schema())
        return jsonify({
            "type": "question_list", 
            "questions": questions,
            "header": "以下是一些您可以询问的问题:"
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/generate_sql', methods=['GET'])
def generate_sql():
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    question = flask.request.args.get('question')

    if question is None:
        return jsonify({"type": "error", "error": "未提供问题"})

    try:
        id = cache.generate_id(question=question)
        sql = vn.generate_sql(question=question)

        cache.set(id=id, field='question', value=question)
        cache.set(id=id, field='sql', value=sql)

        return jsonify(
            {
                "type": "sql", 
                "id": id,
                "text": sql,
            })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/run_sql', methods=['GET'])
@requires_cache(['sql'])
def run_sql(id: str, sql: str):
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    try:
        df = vn.run_sql(sql=sql)

        cache.set(id=id, field='df', value=df)

        return jsonify(
            {
                "type": "df", 
                "id": id,
                "df": df.head(10).to_json(orient='records'),
            })

    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/download_csv', methods=['GET'])
@requires_cache(['df'])
def download_csv(id: str, df):
    csv = df.to_csv()

    return Response(
        csv,
        mimetype="text/csv",
        headers={"Content-disposition":
                 f"attachment; filename={id}.csv"})

@app.route('/api/v0/generate_plotly_figure', methods=['GET'])
@requires_cache(['df', 'question', 'sql'])
def generate_plotly_figure(id: str, df, question, sql):
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    try:
        code = vn.llm.generate_plotly_code(question=question, sql=sql, df_metadata=f"Running df.dtypes gives:\n {df.dtypes}")
        
        # 执行生成的代码
        exec_globals = {'df': df, 'px': None, 'go': None}
        exec_locals = {}
        
        # 导入必要的库
        import plotly.express as px
        import plotly.graph_objects as go
        exec_globals['px'] = px
        exec_globals['go'] = go
        
        exec(code, exec_globals, exec_locals)
        
        # 获取生成的图表
        if 'fig' in exec_locals:
            fig = exec_locals['fig']
            fig_json = fig.to_json()
        else:
            # 如果没有生成fig，创建一个简单的图表
            fig = px.bar(df.head(10), title='数据可视化')
            fig_json = fig.to_json()

        cache.set(id=id, field='fig_json', value=fig_json)

        return jsonify(
            {
                "type": "plotly_figure", 
                "id": id,
                "fig": fig_json,
            })
    except Exception as e:
        # Print the stack trace
        import traceback
        traceback.print_exc()

        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/get_training_data', methods=['GET'])
def get_training_data():
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    try:
        df = vn.get_training_data()
        
        # 获取分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)  # 默认每页50条
        
        # 计算分页
        total = len(df)
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        
        # 获取当前页数据
        page_data = df.iloc[start_idx:end_idx] if not df.empty else df
        
        return jsonify({
            "type": "df", 
            "id": "training_data",
            "df": page_data.to_json(orient='records'),
            "total": total,  # 添加total字段供前端使用
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "pages": (total + per_page - 1) // per_page,
                "has_prev": page > 1,
                "has_next": end_idx < total
            }
        })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/remove_training_data', methods=['POST'])
def remove_training_data():
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    # Get id from the JSON body
    id = flask.request.json.get('id')

    if id is None:
        return jsonify({"type": "error", "error": "未提供ID"})

    try:
        if vn.remove_training_data(id=id):
            return jsonify({"success": True})
        else:
            return jsonify({"type": "error", "error": "无法删除训练数据"})
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/train', methods=['POST'])
def add_training_data():
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    question = flask.request.json.get('question')
    sql = flask.request.json.get('sql')
    ddl = flask.request.json.get('ddl')
    documentation = flask.request.json.get('documentation')

    try:
        id = vn.train(question=question, sql=sql, ddl=ddl, documentation=documentation)

        return jsonify({"id": id})
    except Exception as e:
        print("TRAINING ERROR", e)
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/generate_followup_questions', methods=['GET'])
@requires_cache(['df', 'question', 'sql'])
def generate_followup_questions(id: str, df, question, sql):
    if vn is None:
        return jsonify({"type": "error", "error": "Vanna应用未初始化"})
    
    try:
        followup_questions = vn.llm.generate_followup_questions(question=question, sql=sql, df=df)

        cache.set(id=id, field='followup_questions', value=followup_questions)

        return jsonify(
            {
                "type": "question_list", 
                "id": id,
                "questions": followup_questions,
                "header": "以下是一些您可以继续询问的问题:"
            })
    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/load_question', methods=['GET'])
@requires_cache(['question', 'sql', 'df', 'fig_json', 'followup_questions'])
def load_question(id: str, question, sql, df, fig_json, followup_questions):
    try:
        return jsonify(
            {
                "type": "question_cache", 
                "id": id,
                "question": question,
                "sql": sql,
                "df": df.head(10).to_json(orient='records'),
                "fig": fig_json,
                "followup_questions": followup_questions,
            })

    except Exception as e:
        return jsonify({"type": "error", "error": str(e)})

@app.route('/api/v0/get_question_history', methods=['GET'])
def get_question_history():
    return jsonify({"type": "question_history", "questions": cache.get_all(field_list=['question']) })

@app.route('/')
def root():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(debug=True)
