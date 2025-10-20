from flask import Flask, render_template, request, make_response

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index-cookie-optin_v3.html')

@app.route('/set_cookie', methods=['POST'])
def set_cookie():
    response = make_response(render_template('index-cookie-optin_v3.html'))
    if request.form.get('accept_cookies'):
        response.set_cookie('cookie_consent', 'accepted', max_age=365*24*60*60)  # Set cookie for 1 year
    else:
        response.set_cookie('cookie_consent', 'declined', max_age=0)  # Set cookie for 0
    return response

@app.route('/unset_cookie')
def unset_cookie():
    response = make_response(render_template('index-cookie-optin_v3.html'))
    response.set_cookie('cookie_consent', '', expires=0)  # Unset cookie by setting expiration date to the past
    return response


if __name__ == '__main__':
    app.run(debug=True)
