import ast
from flask import Flask, request, jsonify
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=200000
def analyze(code):
    findings=[]
    try:
        tree=ast.parse(code)
    except SyntaxError as e:
        return [{'line':e.lineno or 1,'rule':'Syntax','message':e.msg}]
    for node in ast.walk(tree):
        def add(rule,message):
            findings.append(dict(line=node.lineno,rule=rule,message=message))
        if isinstance(node,ast.ExceptHandler) and node.type is None:
            add('Bare except','Catch specific exceptions instead.')
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
            if any(isinstance(d,(ast.List,ast.Dict,ast.Set)) for d in node.args.defaults+node.args.kw_defaults):
                add('Mutable default','Use None and initialize inside the function.')
            if node.end_lineno-node.lineno>50:
                add('Long function','Consider splitting this function.')
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('eval','exec'):
            add('Dynamic execution','Avoid executing untrusted strings.')
    for i,line in enumerate(code.splitlines(),1):
        if len(line)>100: findings.append(dict(line=i,rule='Line length',message='Line exceeds 100 characters.'))
    return sorted(findings,key=lambda x:x['line'])
@app.post('/api/analyze')
def run():
    data=request.get_json(silent=True)
    if not isinstance(data,dict) or not isinstance(data.get('code'),str): return jsonify(error='Python source required'),400
    code=data['code']
    if len(code)>100000: return jsonify(error='Source too large'),400
    try: return jsonify(findings=analyze(code))
    except (RecursionError,ValueError): return jsonify(error='Source too complex or invalid'),400
@app.errorhandler(413)
def limit(e): return jsonify(error='Request too large'),413
