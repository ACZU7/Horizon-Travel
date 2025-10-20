from flask import Flask, render_template, request, make_response

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index-cookie-optin_v1.html')

@app.route('/set_cookie', methods=['POST'])
def set_cookie():
    response = make_response(render_template('cookie_accepted.html'))
    response.set_cookie('cookie_accepted', 'true')
    return response

if __name__ == '__main__':
    app.run(debug=True)
