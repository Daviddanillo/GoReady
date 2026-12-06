# Registro de decisões

Decisões que tomamos durante o projeto e o motivo de cada uma.

| # | Decisão | Motivo |
|---|---|---|
| 1 | GitHub Flow como estratégia de branches | Só existe uma versão em produção e a entrega é contínua. GitFlow traria `develop` e `release` sem necessidade. |
| 2 | Viagens guardadas em memória | Mantém o projeto simples, sem banco de dados. Os dados somem quando a aplicação reinicia. |
| 3 | Tabela própria de países (`app/data/paises.json`) | A REST Countries passou a exigir cadastro e chave na versão atual. Para poucos países, uma tabela nossa é mais simples e não depende de segredo. Também não existe API pública confiável de vistos. |
| 4 | Apenas APIs públicas sem chave (Open-Meteo, Frankfurter, Wikipedia) | Nenhuma credencial precisa ser guardada para a aplicação funcionar. |
| 5 | Clima: previsão até 15 dias, depois "clima típico" | A previsão do Open-Meteo só cobre os próximos dias. Para viagens mais distantes, usamos o clima das mesmas datas no ano anterior. |
| 6 | Falha de API externa não derruba o guia | A parte que falhou fica vazia e aparece em `avisos`. O endpoint `/paises/{codigo}` não depende de API externa. |
| 7 | Cache em memória das respostas externas | Evita repetir chamadas: 1 hora para clima e cotação, 1 dia para cidade e Wikipedia. |
