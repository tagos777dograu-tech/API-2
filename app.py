from flask import Flask,request,jsonify
from models.user import User
from database import db
from flask_login import LoginManager,login_user, current_user,logout_user,login_required
from bcrypt import hashpw,checkpw,gensalt

app = Flask(__name__)
app.config["SECRET_KEY"] = "12345678"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:admin123@127.0.0.1:3306/flask-crud"


Login_manager = LoginManager()
db.init_app(app)
Login_manager.init_app(app)

Login_manager.login_view = "login"

@Login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("senha")

    if username and password:
        #login
        user = User.query.filter_by(username=username).first()
        if user and checkpw(str.encode(password),str.encode(user.senha)):
            login_user(user)
            print(current_user.is_authenticated)
            
            return jsonify({"menssagem":"autenticação realizada com sucesso"})

    return jsonify({"menssagem":"credencias invalidas"}), 400

@app.route("/logout",methods=["GET"])
@login_required
def logout():
    logout_user()
    return jsonify({"menssagem":"logout realizado com sucesso"})

@app.route("/user",methods=["POST"])
def create_user():
    data = request.json
    username = data.get("username")
    senha = data.get("senha")
    #recebimento do sistema
    #cadastro = nome + senha 
    
    if username and senha:
        hashed_senha = hashpw(str.encode(senha),gensalt())
        user = User(username=username,senha=hashed_senha, papel="user")
        #add na db as resposta do sistema usando a classe "User"
        db.session.add(user)
        db.session.commit()
        #usando esse conjunto de comandos faz q , um adicione na lista para ser salvo, e o outro salva a lista no banco de dados

        return jsonify({"menssagem":"usuario cadastrado com sucesso"})

    return jsonify({"menssagem":"dados invalidos"}),400

@app.route("/user/<int:id_user>",methods=["GET"])
@login_required
def read_user(id_user):
    #visulizar dados de acrodo com o id do usuario
    user = User.query.get(id_user)
    #criando um variaveu para pega dados do banco de dados 
    if user:
        return {"username":user.username}
        #passando JSON de resposta com o nome do usuario
    return jsonify({"menssagem":"usuario nao encontrado"}), 400


@app.route("/user/<int:id_user>",methods=["PUT"])
@login_required
def update_user(id_user):
    #visulizar dados de acrodo com o id do usuario
    data = request.json
    #receber JSON do usuario da API
    user = User.query.get(id_user)
    #criando um variaveu para pega dados do banco de dados 
    if  id_user != current_user.id and current_user.papel == "user":
        #comparando  id que vai ser mudado com o propro do usuario, e se o papel dele e de user
        #id  tem q ser diferente para fazer uma rota para os admin ser quiserem altera user 
        return jsonify({"menssagem": "operacao nao permitida"}),403
    if user and data.get("senha"):
        user.senha = data.get("senha")
        #usando dados vindo pelo usuario da API para atulizar senha do user
        db.session.commit()
        #comfirmando alteracao  no banco de dados

        return jsonify({"menssgaem":f"usuario {user.username} atulizado"})
    return jsonify({"menssagem":"usuario nao encotrado"}),404

@app.route("/user/<int:id_user>",methods=["DELETE"])
@login_required
def delete_user(id_user):
    #visulizar dados de acrodo com o id do usuario
    user = User.query.get(id_user)
     #criando um variaveu para pega dados do banco de dados 
    if current_user.papel != "admin":
        return jsonify({"menssagem": "operacao nao permitida"}),403
        #identificando se a pessoa q vai fazerr o delete e um admin, caso mao for nao vai conseguir deletar
    if id_user == current_user.id:
        return jsonify({"menssagem":"delecao nao permitida"}),403
    if user:
        db.session.delete(user)
        db.session.commit()
        #conjunto de metodos para deletar "user", variave que tem como parametro o  id, e comfirmar a acao  no banco de dados

        return jsonify({"menssagem":f"usuario {user.username} deletado com sucesso"})
    return jsonify({"menssagem":"usuario nao encontrado"})


@app.route("/hello-world", methods=["GET"])
def hello_word():
    return "HELLO WORLD!"


if __name__ == "__main__":
    app.run(debug=True)
  