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
        if isinstance(node, ast.Assert) and isinstance(node.test, ast.Tuple):
            # A starred expansion alone can be empty at runtime.
            if any(not isinstance(item, ast.Starred) for item in node.test.elts):
                add('Always true assertion',
                    'A nonempty tuple is truthy. Use assert condition, message to check a condition.')
        if isinstance(node, ast.Dict):
            keys = {}
            for key in node.keys:
                # Dynamic expressions and **mapping entries cannot be compared statically.
                if not isinstance(key, ast.Constant):
                    continue
                if key.value in keys:
                    findings.append({
                        'line': key.lineno,
                        'rule': 'Duplicate dictionary key',
                        'message': f'This key replaces the entry on line {keys[key.value]}.',
                    })
                keys[key.value] = key.lineno
        if isinstance(node,ast.ExceptHandler) and node.type is None:
            add('Bare except','Catch specific exceptions instead.')
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            defaults = node.args.defaults + node.args.kw_defaults
            mutable = (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)
            if any(isinstance(d, mutable) for d in defaults):
                add('Mutable default','Use None and initialize inside the function.')
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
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
