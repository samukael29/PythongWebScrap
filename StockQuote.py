#pip install prophet
import yfinance as yf
from prophet import Prophet
from prophet.plot import plot_plotly

dados = yf.Ticker("PETR4.SA").history("2y")
#dados.shape()
dados.head()
treinamento = dados.reset_index() #data que era index agora virou um campo
treinamento["Date"] # mostra a coluna date
treinamento["Date"] = treinamento["Date"].dt.date
treinamento = treinamento[["Date", "Close"]]
treinamento.columns = ["ds","y"] #date tem que ser transformado em ds e valores em y, para que a biblioteca do prophet possa entender os dados para fazer o treinamento dos dados

#criação do modelo de aprendizado de maquina
modelo = Prophet()

#treinando o modelo
modelo.fit(treinamento)

#gerando datas futuras
datas_futuras = modelo.make_future_dataframe(30)

#gerando previsões
previsoes =  modelo.predict(datas_futuras)
previsoes.head()

#visualizando as previsões
plot_plotly(modelo, previsoes)


