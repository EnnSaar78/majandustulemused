from flask import Flask, render_template, request
from zeep import Client

app = Flask(__name__)

# WSDL URL
wsdl_url = 'https://demo-ariregxmlv6.rik.ee/'

# Autentimisandmed – asenda enda andmetega!
KASUTAJANIMI = 'enn.saar'
PAROOL = 'ELnvv,120mjnr'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/query', methods=['POST'])
def query():
    registrikood = request.form['registrikood']

    client = Client(wsdl=wsdl_url)
    keha = {
        'ariregister_kasutajanimi': KASUTAJANIMI,
        'ariregister_parool': PAROOL,
        'ariregistri_kood': registrikood
    }

    try:
        result = client.service.esindus_v1(keha=keha)
    except Exception as e:
        result = f"Tekkis viga päringul: {e}"

    return render_template('index.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)