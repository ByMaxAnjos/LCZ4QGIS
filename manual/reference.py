"""Referência dos 41 algoritmos do LCZ4QGIS, em português.

Cada entrada descreve o que a ferramenta faz, quando usar, um exemplo de
execução no QGIS e como ler a saída. O texto entre **asteriscos** vira negrito
e o texto entre `crases` vira código no HTML/PDF.
"""
from __future__ import annotations

REF = {
    # ---------------------------------------------------------- 1. Mapas LCZ
    "lcz_get_map": {
        "summary": "Baixa o mapa LCZ global e recorta-o para uma cidade ou uma área de interesse (polígono).",
        "when": "Use quando ainda não tem um mapa LCZ. Precisa de internet e de **City** ou de uma camada poligonal em **...or area of interest (polygons)**. Informe apenas um dos dois.",
        "steps": [
            "Em **City**, digite `Berlin` ou um nome com país, como `São Paulo, Brazil`. Deixe a área de interesse vazia.",
            "Para usar seu próprio limite, carregue um polígono em **...or area of interest (polygons)** e deixe **City** vazio.",
            "Defina o destino em **LCZ map** e clique em **Run**.",
        ],
        "result": "GeoTIFF de banda única com classes LCZ de 1 a 17 (0 = sem dado), já com a tabela de cores LCZ. Apenas os pixels da sua área são transferidos; o arquivo global não é baixado inteiro.",
        "watch": "O nome da cidade é resolvido pelo OpenStreetMap/Nominatim. Nomes ambíguos podem retornar outro município; nesses casos, use um polígono.",
    },
    "lcz_get_map_euro": {
        "summary": "Baixa o mapa LCZ europeu de 100 m e recorta-o para a sua cidade ou polígono.",
        "when": "Indicado para áreas dentro da Europa quando você quer o produto regional europeu. Fora da Europa, use **Get LCZ map (global)**.",
        "steps": [
            "Em **City**, digite `Paris` ou outra cidade europeia.",
            "Deixe a área de interesse vazia ou forneça um polígono dentro da Europa.",
            "Defina o destino em **LCZ map** e clique em **Run**.",
        ],
        "result": "GeoTIFF recortado com classes de 1 a 17 (0 = sem dado). Se a área estiver fora da cobertura europeia, a ferramenta interrompe e orienta usar o mapa global.",
    },
    "lcz_get_map_usa": {
        "summary": "Baixa o mapa LCZ dos Estados Unidos contíguos (CONUS) e recorta-o para a sua cidade ou polígono.",
        "when": "Use apenas para áreas nos 48 estados contíguos. Alasca, Havaí e outras regiões precisam de **Get LCZ map (global)**.",
        "steps": [
            "Em **City**, digite `Chicago` ou outra cidade dentro do CONUS.",
            "Deixe a área de interesse vazia ou use um polígono dentro do CONUS.",
            "Defina o destino em **LCZ map** e clique em **Run**.",
        ],
        "result": "GeoTIFF recortado com classes de 1 a 17. Áreas fora do CONUS são rejeitadas com uma mensagem que indica o mapa global.",
    },
    "lcz_get_map_generator": {
        "summary": "Baixa um mapa LCZ produzido no WUDAPT LCZ Generator a partir do ID da factsheet, ou o mapa de exemplo embutido no LCZ4py quando o ID fica vazio.",
        "when": "Use quando você já enviou áreas de treinamento ao LCZ Generator e quer o mapa resultante no QGIS. O ID é o código longo que aparece no endereço da factsheet. Deixe **LCZ Generator id** vazio para baixar o mapa de exemplo do LCZ4py como teste rápido.",
        "steps": [
            "Abra seu mapa em `lcz-generator.rub.de/factsheets/` e copie o ID do endereço, ou deixe o campo vazio para usar o exemplo embutido.",
            "Cole o ID em **LCZ Generator id**. Em **Band**, mantenha `lczFilter` para o mapa filtrado ou use `lcz` para a classificação bruta.",
            "Defina o destino em **LCZ map** e clique em **Run**.",
        ],
        "result": "GeoTIFF de banda única com classes de 1 a 17 (0 = sem dado). O padrão `lczFilter` remove pixels isolados; `lcz` preserva a classificação original.",
    },
    "lcz_get_meta_tree": {
        "summary": "Baixa o mapa global de altura do dossel arbóreo Meta/WRI (CHM v2) recortado para a sua cidade ou polígono.",
        "when": "Use quando precisar de altura da vegetação como covariável ambiental, por exemplo para comparar cobertura arbórea entre classes LCZ. Não é um mapa LCZ. A resolução padrão de 10 m equilibra detalhe e tamanho de arquivo; use 0 para manter a resolução nativa de cerca de 1,2 m, que gera arquivos muito grandes. O resultado fica em EPSG:3857 (Web Mercator) e é armazenado em cache.",
        "steps": [
            "Em **City**, digite `Juiz de Fora` e deixe a área de interesse vazia.",
            "Mantenha **Resolution (m)** em `10`, ou aumente para `20` se quiser um arquivo menor.",
            "Defina o destino em **Canopy height** e clique em **Run**.",
        ],
        "result": "GeoTIFF de altura do dossel em metros (255 = sem dado), alinhado à área de estudo. Use **Plot LCZ vs. continuous variable** para comparar a altura da vegetação entre classes LCZ.",
        "watch": "A resolução nativa é de cerca de 1,2 m e gera arquivos muito grandes. Evite reduzir bastante o valor de resolução em áreas extensas.",
    },
    "lcz_clear_cache": {
        "summary": "Apaga o cache local do LCZ4py com limites geocodificados e rasters recortados.",
        "when": "Use quando um limite geocodificado ou um mapa recortado em cache parecer desatualizado, ou quando quiser forçar o próximo download de uma cidade. A ferramenta não altera configurações nem resultados salvos. Não tem entradas.",
        "steps": [
            "Confirme que os resultados que deseja manter estão salvos na pasta do projeto, e não apenas no cache.",
            "Execute **Clear LCZ4py cache** sem preencher entradas.",
        ],
        "result": "Os arquivos `study_area_*` e `clipped_*` da pasta `~/.lcz4r_cache` são removidos. Outros caches (pilhas de LST, grades, UCP) permanecem; para apagá-los, remova as subpastas correspondentes manualmente. O próximo download de mapas exigirá internet e poderá demorar mais.",
        "watch": "A ferramenta não esvazia todo o `~/.lcz4r_cache`: ela apaga apenas limites de área de estudo e mapas recortados na raiz do cache.",
    },

    # ---------------------------------------------- 2. Visualização e área
    "lcz_plot_map": {
        "summary": "Gera um mapa pronto para publicação de um raster LCZ, ou de uma pilha contínua como a LST, com legenda e elementos cartográficos.",
        "when": "Use depois de obter um mapa LCZ ou uma pilha de LST, quando precisar de uma figura limpa para relatório ou artigo. **Data type** em `auto` reconhece códigos LCZ e pilhas float; mude apenas se a detecção errar.",
        "steps": [
            "Conecte o mapa LCZ de Berlim em **LCZ map**.",
            "Mantenha **Data type** em `auto`, **Scale bar** e **North arrow** ligados. Marque **Use colour-blind palette** se a figura for impressa ou lida por pessoas com deficiência de visão de cores.",
            "Abra **Title** e escreva `Local Climate Zones of Berlin`; nos parâmetros avançados, escolha `nature` em **Figure style** e `600` em **Print resolution (DPI)** para impressão (o padrão é 300 DPI).",
            "Defina o destino em **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "Figura em alta resolução com legenda LCZ, título e elementos cartográficos. O PNG sai com a resolução escolhida (300 DPI por padrão, até 1200 DPI) e com o tamanho físico do estilo selecionado. Barra de escala e seta de norte dependem de um CRS projetado; camadas geográficas (latitude/longitude) omitem a barra automaticamente. Pilhas float mostram uma barra de cores contínua no lugar da legenda de classes.",
    },
    "lcz_cal_area": {
        "summary": "Calcula a área e a participação percentual de cada classe LCZ e desenha um gráfico de barras, pizza, rosca, sunburst ou treemap.",
        "when": "Use para descrever quanto de uma cidade ou bairro pertence a cada classe LCZ. Precisa apenas do mapa LCZ, sem dados de estações. Barras comparam classes com mais precisão; pizza e rosca mostram proporções rapidamente; sunburst e treemap destacam hierarquia e área relativa.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Escolha **Chart type** como `bar` (ou `pie`, `donut`, `sunburst`, `treemap`) e marque **Use colour-blind palette** se necessário.",
            "Defina os destinos de **Table (CSV)** e **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "Tabela CSV com área (km²) e participação (%) de cada classe presente, além de um gráfico nas cores LCZ. Em rasters geográficos, a área de cada célula é calculada pela latitude da linha; em rasters projetados, pelo tamanho do pixel na unidade do CRS.",
    },
    "lcz_plot_parameters": {
        "summary": "Mapeia parâmetros da pilha criada por **Get LCZ parameters** ou gera gráficos comparativos de parâmetros e índices espectrais.",
        "when": "Use depois de **Get LCZ parameters** para visualizar um parâmetro, um subconjunto ou todos. `map` é o gráfico padrão. Para `scatter`, `radar` e `correlation`, conecte o mapa LCZ em **LCZ map (needed for scatter, radar and correlation)**; para `scatter`, informe também os nomes em **Scatter: X parameter/index name** e **Scatter: Y parameter name** (por exemplo `svf_mean` e `BSF_mean`). O diálogo valida essas entradas antes de executar. Em `radar`, os parâmetros são normalizados por padrão e podem ser restritos a algumas classes LCZ nos parâmetros avançados.",
        "steps": [
            "Conecte o GeoTIFF gerado por **Get LCZ parameters** em **Parameters stack**.",
            "Em **Parameters**, selecione `svf_mean`; deixe vazio e marque **Plot all parameters** para mapear todas as bandas.",
            "Para mapas, mantenha **Chart type** em `map` e **Facet panels into one figure** ligado. Para comparar dois parâmetros, escolha `scatter`, conecte o mapa LCZ e preencha os nomes X e Y.",
            "Escolha **Figure style**, a resolução em DPI e o destino; clique em **Run**.",
        ],
        "result": "Para `map`, gera uma figura por parâmetro selecionado (arquivos extras com sufixos `_2`, `_3` etc.) ou uma figura facetada. Para `scatter`, `radar` e `correlation`, gera uma figura comparativa única. O renderizador padrão é o Matplotlib estático, sem necessidade de navegador.",
    },
    "plot_lcz_relationship": {
        "summary": "Compara um raster contínuo, como LST, chuva ou altura de dossel, entre classes LCZ com gráficos de caixa, violino, dispersão ou mapa de calor.",
        "when": "Use quando tiver um mapa LCZ e um raster de banda única para a mesma área. A ferramenta responde perguntas como: classes com árvores densas são mais frias do que classes compactas?",
        "steps": [
            "Conecte o mapa LCZ e um raster de LST de uma única data (exporte uma banda se a pilha tiver várias datas).",
            "Defina **Variable name** como `LST` e **Units** como `°C`.",
            "Escolha **Chart type** `box`, um **Figure style** e o destino da figura; clique em **Run**.",
        ],
        "result": "Gráfico com a distribuição (caixa ou violino), dispersão por pixel com ajuste, ou mapa de calor agregado da variável por classe LCZ. A dispersão inclui ajuste OLS com R² e valor de p; o raster da variável é reamostrado para a grade LCZ antes da comparação.",
    },
    "plot_grid_only": {
        "summary": "Desenha uma camada de grade ou malha (polígonos ou pontos) colorida por um campo numérico ou categórico, com basemap web opcional.",
        "when": "Use para qualquer grade, malha ou limite, dentro ou fora da análise LCZ: municípios, células de clima em grade, polígonos LCZ e outros. O basemap web é opcional e exige internet.",
        "steps": [
            "Conecte uma camada de municípios em **Grid (polygons)**.",
            "Em **Colour by field**, escolha a coluna de chuva. Campos numéricos geram barra de cores; texto gera legenda discreta.",
            "Defina **Colormap** como `Blues`, marque **Add web basemap** se quiser e preencha **Title** e o destino.",
            "Clique em **Run**.",
        ],
        "result": "Mapa da camada com legenda ou barra de cores. Se o basemap não carregar, a figura ainda é gerada com um aviso; os tiles não são incorporados ao projeto.",
    },

    # ------------------------------------------- 3. Parâmetros morfológicos
    "lcz_get_parameters": {
        "summary": "Atribui 34 parâmetros morfológicos e térmicos LCZ, como fator de visão do céu, comprimento de rugosidade e altura de edificações, a cada pixel conforme a sua classe LCZ.",
        "when": "Use depois de criar um mapa LCZ quando precisar da tabela padrão de parâmetros em rasters ou polígonos. Os valores vêm da tabela de referência publicada para cada classe, não de medições locais. Deixe **Parameters to keep** vazio para gerar os 34.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map (GeoTIFF, classes 1–17; 0 = no data)**.",
            "Em **Parameters to keep**, selecione nomes como `svf_mean` e `z0`; deixe vazio para manter todos os 34.",
            "Defina o destino de **Parameters stack**. Opcionalmente defina **Parameters (polygons)** para obter um polígono por classe LCZ.",
            "Clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com nomes nas bandas. Com todos os 34 parâmetros, a pilha inclui também a banda de classe LCZ (35 bandas); com um subconjunto, saem apenas os parâmetros escolhidos. Se solicitado, um GeoPackage traz um polígono por classe LCZ com os valores como atributos.",
        "watch": "Dois pixels da mesma classe LCZ recebem exatamente os mesmos valores de parâmetro. A variação entre mínimo e máximo de uma classe representa a faixa entre cidades na literatura, não a variação dentro do seu mapa.",
    },
    "lcz_get_ucp": {
        "summary": "Baixa e alinha Parâmetros do Dossel Urbano (UCP), como altura e fração construída, cobertura vegetal e rugosidade, à sua área LCZ.",
        "when": "Use quando precisar de covariáveis de forma urbana observadas por sensoriamento remoto, por exemplo como preditores em **Interpolate with machine learning + UCP**. Exige internet; os dados brutos ficam em `~/.lcz4r_cache/ucp`. Sem estações você recebe uma pilha raster; com estações, uma tabela CSV com os valores nos pontos.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**. Deixe **Stations (points, optional)** vazio para gerar uma pilha raster.",
            "Mantenha **GHSL (built-up and population)**, **WUMPOD (building morphology)**, **Vegetation and canopy cover** e **Directional parameters (street canyons)** marcados para a pilha completa, ou desmarque o que não precisa.",
            "Defina o destino de **UCP stack** e clique em **Run**.",
        ],
        "result": "Sem estações: GeoTIFF multibanda de UCP alinhado ao mapa LCZ. Com uma camada de pontos em **Stations**: CSV com os valores de UCP em cada estação; nesse modo a pilha raster não é gerada. O primeiro download costuma ser grande.",
        "watch": "As camadas GHSL podem ser pesadas em áreas extensas. Para um teste inicial, desmarque GHSL e mantenha WUMPOD, vegetação e parâmetros direcionais.",
    },

    # --------------------------------------------------- 4. Sensoriamento remoto
    "lcz_get_lst": {
        "summary": "Monta uma pilha diária de Temperatura da Superfície Terrestre (LST) alinhada ao mapa LCZ, com dados de GOES, Sentinel-3 ou Landsat.",
        "when": "Use quando precisar de temperatura de superfície por satélite para SUHI ou comparação com classes LCZ. Escolha a fonte por região e resolução: GOES cobre as Américas a cerca de 2 km, Sentinel-3 é global a cerca de 1 km e Landsat é mais fino, com intervalo maior entre imagens. Use `both` para combinar GOES nas Américas e Sentinel-3 nos demais dias.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Source** como `sentinel3`, **Start date** `2024-07-01` e **End date** `2024-07-10`.",
            "Mantenha **Units** em `C`, defina o destino de **LST stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda em °C (ou K), com uma banda por data utilizável e nomeada pela data. Pixels sem cena válida ficam sem dado. **Target hour** seleciona o horário diurno das imagens GOES e é ignorado no Sentinel-3.",
        "watch": "A cobertura de nuvens reduz o número de datas válidas. Em séries curtas, verifique quantas bandas foram geradas antes de calcular médias.",
    },
    "lcz_get_planetary_computer": {
        "summary": "Baixa Sentinel-2, Landsat, cobertura da terra, elevação e outras camadas do Microsoft Planetary Computer, recortadas e alinhadas ao mapa LCZ.",
        "when": "Use para obter as bandas ópticas necessárias aos índices espectrais (NDVI, NDBI, NDWI) ou camadas estáticas como cobertura da terra e elevação. O Planetary Computer é gratuito e anônimo. Coleções temporais exigem data inicial e final; coleções estáticas ignoram as datas.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Collection** como `sentinel-2-l2a`, **Start date** `2024-06-01` e **End date** `2024-08-31`.",
            "Mantenha **Max cloud cover (%)** em `30`, ou reduza para `20` se quiser cenas mais limpas.",
            "Preencha **Assets/bands** apenas se precisar de bandas extras, como `B11` para NDBI e MNDWI. Defina o destino e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com cada banda nomeada pela chave do ativo (por exemplo `B04`, `B03`, `B02`, `B08`). Os ativos padrão variam por coleção. Use a pilha diretamente em **Compute spectral indices**.",
    },
    "lcz_get_indices": {
        "summary": "Calcula índices espectrais como NDVI, NDBI e NDWI a partir de uma pilha do Planetary Computer, mantendo a grade LCZ.",
        "when": "Use depois de **Get Planetary Computer imagery**. São 56 índices disponíveis, cada um com exigências próprias de bandas: NDVI usa vermelho e infravermelho próximo (`B04` e `B08` no Sentinel-2); NDBI, MNDWI, NDMI, BSI e BUI também usam infravermelho de ondas curtas (`B11` ou `B12`); LST precisa de uma banda termal do Landsat. As bandas padrão do Sentinel-2 (vermelho, verde, azul e infravermelho próximo) permitem 28 índices.",
        "steps": [
            "Conecte a pilha Sentinel-2 em **Imagery stack**.",
            "Em **Indices**, deixe vazio para calcular todos os índices permitidos pelas bandas, ou selecione alguns, como `NDVI` e `NDWI`. Para NDBI, inclua `B11` na pilha de imagens.",
            "Defina o destino de **Indices stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por índice solicitado, nomeada pelo índice. Pixels fora do limite LCZ ou ausentes na origem permanecem sem dado. Use a pilha em **Statistics of spectral indices per LCZ** ou em **Plot LCZ morphological parameters**.",
    },
    "lcz_cal_indices": {
        "summary": "Resume cada índice espectral por classe LCZ e gera gráficos de caixa, barras, dispersão, radar, correlação ou tamanho de efeito com tabela de estatísticas.",
        "when": "Use depois de **Compute spectral indices**, com o mesmo mapa LCZ. `box`, `bar`, `both` e `all` resumem as classes; `scatter` precisa de dois nomes de índice em **Scatter: X index** e **Scatter: Y index** (avançado) e, opcionalmente, um terceiro em **Scatter: third index controlling marker size**; `radar` compara perfis por classe; `correlation` mostra a matriz de Pearson; `effect_size` calcula o d de Cohen entre classes construídas (LCZ 1–10) e naturais (LCZ 11–17).",
        "steps": [
            "Conecte o mapa LCZ e a pilha de índices em **LCZ map** e **Indices stack**.",
            "Deixe **Indices** vazio para usar todas as bandas, ou liste apenas `NDVI, NDBI`.",
            "Escolha **Chart type** `box` (ou `bar`, `both`, `effect_size`, `radar`, `correlation`, `all`). Para `scatter`, preencha os campos X e Y nos parâmetros avançados.",
            "Escolha **Figure style** e os destinos de **Table (CSV)** e **Figure (PNG)**; clique em **Run**.",
        ],
        "result": "Tabela CSV longa com uma linha por índice e classe LCZ (contagem, média, mediana, desvio padrão, mínimo, máximo, quartis e limites de confiança de 95%) e o gráfico escolhido. Caixas mostram a distribuição completa; barras mostram médias com intervalos de confiança; tamanho de efeito ordena os índices pelo d de Cohen entre construído e natural; radar compara vários índices ao mesmo tempo.",
    },

    # ------------------------------------- 5. Clima e ambiente em grade
    "lcz_grid_chirps": {
        "summary": "Baixa a chuva CHIRPS (mensal, diária ou anual) e reamostra para a grade LCZ.",
        "when": "Use para contexto de precipitação, balanço hídrico ou como entrada do SPI. O CHIRPS é quase global, com cerca de 5,5 km. Escolha a etapa temporal, os anos e, se quiser, os meses; deixe **Months** vazio para os doze meses.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Resolution** como `monthly`, **Years** `2023` e **Months** `1,2`.",
            "Mantenha **Resampling** em `average`, defina o destino de **Rainfall stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda em milímetros, uma banda por mês (ou dia/ano), com datas ISO nos nomes das bandas. Use **Statistics of a gridded stack per LCZ** para resumir por classe LCZ, ou **Plot LCZ vs. continuous variable** depois de exportar uma banda.",
    },
    "lcz_grid_era5": {
        "summary": "Baixa variáveis climáticas diárias do ERA5-Land para a América Latina, sem conta ou chave, e alinha à grade LCZ.",
        "when": "Use para dados diários na América Latina. Não pede credenciais. Para outras regiões, ou para médias mensais no mundo todo, use **ERA5-Land monthly on the LCZ grid (global, CDS API)**. Códigos de variável: `t2m` (temperatura média do ar a 2 m), `t2m_max` e `t2m_min` (extremas diárias), `td2m` (ponto de orvalho), `u10` e `v10` (componentes do vento), `sp` (pressão na superfície) e `tp` (precipitação total).",
        "steps": [
            "Conecte um mapa LCZ dentro da América Latina em **LCZ map**.",
            "Defina **Years** `2023` e **Months** `1,2`.",
            "Em **Variables**, mantenha `t2m` e `tp` (acrescente outras se necessário) e **Resampling** em `average`.",
            "Defina o destino de **ERA5 stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por variável e dia, nomeada `variavel_data`. As unidades são convertidas para °C, mm e hPa; o vento permanece em m/s. Áreas fora do espelho da América Latina param com uma mensagem que indica a ferramenta global.",
    },
    "lcz_grid_era5_global": {
        "summary": "Baixa médias mensais globais do ERA5-Land pelo CDS API do Copernicus e alinha à grade LCZ.",
        "when": "Use para qualquer região fora da América Latina, ou quando médias mensais bastam. Exige conta gratuita e chave do Copernicus CDS. Crie uma configuração de autenticação no QGIS (autenticação básica, com a chave CDS como senha) e selecione-a em **CDS credentials**. As médias mensais oferecem `t2m`, `td2m`, `u10`, `v10`, `sp` e `tp`; não há máxima/mínima diária.",
        "steps": [
            "Crie uma configuração de autenticação no QGIS com a chave da API do CDS no campo de senha.",
            "Conecte o mapa LCZ em **LCZ map** e defina **Years** `2023`.",
            "Mantenha **Variables** em `t2m` e `tp` e selecione sua configuração em **CDS credentials**.",
            "Defina o destino de **ERA5 stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por variável e mês, nomeada `variavel_data`. Temperaturas em °C, precipitação em mm e pressão em hPa. Os pedidos entram na fila do CDS; a primeira execução pode levar vários minutos.",
    },
    "lcz_grid_pdsi": {
        "summary": "Baixa o Índice de Severidade de Seca de Palmer (PDSI) mensal do TerraClimate e reamostra para a grade LCZ.",
        "when": "Use para adicionar contexto de seca a um estudo LCZ. O PDSI já vem calculado, sem necessidade de período de calibração. Deixe **Years** vazio para usar os dois últimos anos completos.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Years** `2023` e deixe **Months** vazio para todos os meses.",
            "Mantenha **Resampling** em `average`, defina o destino de **PDSI stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda mensal. Valores negativos indicam condição mais seca que o normal (cerca de -2 a -4 é seca; abaixo de -4, seca extrema); positivos indicam condição úmida. Use **Statistics of a gridded stack per LCZ** para comparar classes.",
    },
    "lcz_grid_pollution_ghap": {
        "summary": "Baixa camadas de poluição do ar do GHAP (PM2.5, O3, CO) e alinha à grade LCZ.",
        "when": "Use para contexto de qualidade do ar sem credenciais. Escolha **Pollutants**, **Resolution** e, se quiser, anos e meses. O O3 e o CO só existem em base anual; o PM2.5 tem produtos mensal e diário.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Pollutants** como `pm25`, **Resolution** `monthly`, **Years** `2020` e **Months** `6,7,8`.",
            "Defina o destino de **Pollution stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por poluente e período, nomeada `poluente_data`. Use **Statistics of a gridded stack per LCZ** para comparar classes ou **Plot LCZ vs. continuous variable** para uma banda específica.",
    },
    "lcz_grid_pollution_merra2": {
        "summary": "Baixa camadas de aerossóis do NASA MERRA-2 (PM2.5, AOD, SO2) e alinha à grade LCZ.",
        "when": "Use quando precisar de aerossóis ou AOD do MERRA-2. Exige uma conta gratuita do NASA Earthdata Login. No QGIS, crie uma configuração de autenticação básica com usuário e senha do Earthdata e selecione-a em **Earthdata credentials**. O SO2 só está disponível mensalmente.",
        "steps": [
            "Crie uma configuração de autenticação no QGIS com usuário e senha do Earthdata.",
            "Conecte o mapa LCZ em **LCZ map**, defina **Pollutants** `pm25, aod`, **Resolution** `monthly` e **Years** `2023`.",
            "Selecione sua configuração em **Earthdata credentials**, defina o destino de **Pollution stack** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por poluente e período, nomeada `poluente_data`. O PM2.5 é derivado das espécies de aerossol do MERRA-2 e expresso em µg/m³; o AOD é adimensional.",
    },
    "lcz_cal_indexes": {
        "summary": "Resume qualquer banda de uma pilha em grade alinhada à LCZ (chuva, ERA5, PDSI, poluição ou LST) por classe LCZ.",
        "when": "Use depois de qualquer ferramenta de grade para calcular estatísticas zonais por classe LCZ. A pilha precisa ser o GeoTIFF gerado por essa ferramenta, na mesma grade do mapa LCZ. Deixe **Band** vazio para agrupar todas as bandas, ou informe o nome da banda ou o número começando em 1.",
        "steps": [
            "Conecte o mapa LCZ e o GeoTIFF do CHIRPS em **Gridded stack**.",
            "Deixe **Band** vazio para agrupar todos os meses, ou digite `1` para o primeiro mês.",
            "Defina **Variable label** como `Rainfall` e **Units** como `mm`.",
            "Escolha os destinos de **Table (CSV)** e **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "Tabela com uma linha por classe LCZ (número de pixels, média, desvio padrão, mínimo, máximo e mediana) e gráfico das médias por classe. Use **Band** para não misturar datas ou variáveis no mesmo resumo.",
    },

    # ------------------------------------------- 6. Séries temporais e anomalias
    "lcz_ts": {
        "summary": "Plota séries temporais de observações de estações, como temperatura do ar, agregadas e comparadas por classe LCZ.",
        "when": "Use com um mapa LCZ e observações de estações. Cada estação recebe a classe LCZ do pixel onde está. Escolha a frequência de agregação (hora a ano) e, se quiser, separe o gráfico por estação do ano, mês ou horário.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map** e a camada de pontos de Berlim em **Station observations**.",
            "Escolha **Date/time field**, **Variable field** e **Station id field**.",
            "Defina **Time frequency** como `hour` e **Chart type** `basic_line`. Opcionalmente defina **Split by** como `month`.",
            "Defina os destinos de **Figure (PNG)** e da tabela opcional **Table (CSV)** e clique em **Run**.",
        ],
        "result": "Uma curva por classe LCZ (ou um mapa de calor) da variável agregada, com tabela opcional. Estações fora de classes LCZ válidas (1 a 17) são excluídas. Use os filtros avançados de ano, mês e data para restringir o período.",
    },
    "lcz_anomaly": {
        "summary": "Mostra quanto cada estação, e sua classe LCZ, está mais quente ou mais fria do que a média da rede.",
        "when": "Use para comparar estações ou classes LCZ com a média de todas as estações no período escolhido. Anomalias positivas são mais quentes que a média da rede; negativas, mais frias.",
        "steps": [
            "Conecte o mapa LCZ e a camada de estações de Berlim e escolha **Date/time field**, **Variable field** e **Station id field**.",
            "Mantenha **Chart type** em `diverging_bar` (ou escolha `bar`, `dot`, `lollipop` ou `scatter`).",
            "Deixe **Split by** vazio para um gráfico, ou escolha `season` ou `month` para painéis.",
            "Defina os destinos da figura e da tabela opcional e clique em **Run**.",
        ],
        "result": "Gráfico ordenado pela anomalia, com anomalias quentes de um lado do zero e frias do outro, e tabela opcional com estação, LCZ, valor médio, referência, anomalia e contagem. A referência é a média da rede em cada passo temporal.",
    },
    "lcz_anomaly_map": {
        "summary": "Interpola as anomalias das estações em relação à média da rede e gera um raster alinhado ao mapa LCZ.",
        "when": "Use para transformar anomalias de estações em um mapa contínuo. São necessárias pelo menos duas estações com dados no mesmo passo temporal. A krigagem é o método padrão; **Use LCZ as drift** (krigagem com deriva externa) usa o padrão de classes LCZ como tendência quando há pelo menos duas classes entre as estações.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Defina **Spatial resolution (m)** como `100` e **Temporal resolution** como `hour` (ou `day`).",
            "Mantenha **Method** `krige`, **Variogram model** `Sph` e **Use LCZ as drift** marcado.",
            "Defina o destino de **Anomaly raster** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda com uma banda por passo temporal (ou por grupo quando **Split by** é definido). Cada banda é a anomalia interpolada: valor da estação menos a média da rede naquele passo.",
    },

    # ------------------------------------------------------ 7. Ilha de calor urbana
    "lcz_uhi_intensity": {
        "summary": "Calcula a intensidade da Ilha de Calor Urbana (ICU) do ar a partir de estações: média urbana menos média rural.",
        "when": "Use com temperatura do ar de estações e um mapa LCZ. Com **Urban/rural definition** em `LCZ`, classes construídas 1 a 10 são urbanas e classes naturais 11 a 16 são rurais (corpos d'água, classe 17, ficam fora). Com `manual`, informe você mesmo as listas de IDs urbanos e rurais.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Defina **Time frequency** `hour`, **Urban/rural definition** `LCZ` e **Split by** `month` se quiser um painel por mês.",
            "Marque **Group urban/rural in one panel** para mostrar temperaturas e ICU juntas.",
            "Defina os destinos da figura e da tabela opcional e clique em **Run**.",
        ],
        "result": "Série temporal de ICU (urbano menos rural, em °C) e tabela opcional com médias urbana, rural e ICU. Passos sem observação válida de um dos lados são descartados, evitando tratar ausência de referência rural como zero. Para temperatura de superfície por satélite, use **Surface UHI (LST-based)**.",
    },
    "lcz_uhi_surface": {
        "summary": "Calcula métricas de Ilha de Calor Urbana de Superfície (SUHI) a partir de uma pilha de LST e de um mapa LCZ.",
        "when": "Use depois de **Get land surface temperature**. Escolha um método por execução para obter um resultado claro. `urban_rural` compara médias urbana e rural; `percentile` usa um percentil baixo rural como linha de base; `lcz` compara cada classe com a classe de referência; `utfvi` mapeia classes de conforto térmico; `hotspot` encontra agrupamentos significativos de calor ou frio; `transect` monta o gradiente urbano-rural; `persistence` mostra a fração de datas em que cada pixel ficou acima da referência rural.",
        "steps": [
            "Conecte o mapa LCZ e a pilha de LST (mesma grade) em **LCZ map** e **LST stack**.",
            "Defina **Method** como `lcz` e mantenha **Reference LCZ (rural)** em `14` (vegetação herbácea), ou ajuste para a sua classe rural.",
            "Escolha **Figure style** e os destinos de **Table (CSV)** e **Figure (PNG)**. Para métodos espaciais, defina também **SUHI raster**.",
            "Clique em **Run**.",
        ],
        "result": "Figura e tabela do método escolhido (por exemplo, ΔT médio por classe LCZ em relação à referência) e raster para métodos espaciais como `percentile`, `hotspot`, `transect` e `persistence`. SUHI mede temperatura de superfície; interprete junto com a ICU de estações, não no lugar dela.",
        "watch": "Evite `percentile` com percentis muito baixos em imagens Sentinel-3 sem máscara de nuvem: pixels frios de nuvem podem virar uma falsa referência rural. Prefira percentis a partir de 25 ou inspecione `n_rural`.",
    },

    # ------------------------------------- 8. Interpolação e geoestatística
    "lcz_interp_map": {
        "summary": "Interpola temperatura do ar (ou outra variável) de estações para uma grade regular alinhada ao mapa LCZ usando krigagem, RBF ou IDW.",
        "when": "Use quando precisar de uma superfície contínua a partir de observações. Krigagem com LCZ como deriva é o padrão informado por LCZ. RBF e IDW são alternativas mais rápidas que ignoram a classe LCZ. Avalie a qualidade antes com **Evaluate interpolation**.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Defina **Spatial resolution (m)** `100` e **Temporal resolution** `hour`.",
            "Mantenha **Method** `krige`, **Variogram model** `Sph` e **Use LCZ as drift** marcado.",
            "Defina o destino de **Interpolated raster** e clique em **Run**.",
        ],
        "result": "GeoTIFF multibanda alinhado à grade LCZ, com uma banda por passo temporal (ou por grupo com **Split by**). Na krigagem com deriva são necessárias pelo menos duas classes LCZ distintas entre as estações; sem isso, usa-se krigagem ordinária.",
    },
    "lcz_interp_map_plus": {
        "summary": "Prevê uma superfície de temperatura a partir de estações e Parâmetros do Dossel Urbano usando Random Forest ou regressão linear (OLS), para áreas com poucas estações.",
        "when": "Use quando a rede de estações é esparsa e preditores LCZ/UCP podem fornecer detalhe espacial. Escolha Random Forest para relações não lineares ou OLS para um modelo linear rápido e interpretável. A primeira execução baixa camadas UCP e pode demorar.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Model** `rf`, **Spatial resolution (m)** `100` e **Temporal resolution** `hour`.",
            "Defina **Trees (rf)** como `200`; deixe **PCA on predictors** e **Add LCZ parameters as predictors** desmarcados a menos que precise.",
            "Defina o destino de **Interpolated raster** e, se quiser, **Uncertainty raster** e **Feature importance (CSV)**. Clique em **Run**.",
        ],
        "result": "GeoTIFF previsto na grade LCZ, raster opcional de incerteza (dispersão das árvores do Random Forest) e CSV opcional com a importância dos preditores. Valide o modelo separadamente com **Evaluate ML interpolation**.",
        "watch": "Random Forest pode gerar valores fora da faixa observada nas estações e não extrapola bem para áreas sem qualquer estação próxima. Compare sempre com a validação cruzada.",
    },
    "lcz_interp_eval": {
        "summary": "Estima a precisão da interpolação por krigagem, RBF ou IDW com validação cruzada leave-one-out ou hold-out.",
        "when": "Use antes de confiar em um mapa interpolado, ou para comparar métodos. **Leave-one-out cross-validation** vem marcado; desmarque para usar uma divisão aleatória hold-out controlada por **Train ratio**.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Leave-one-out cross-validation** marcado, **Temporal resolution** `hour` e **Variogram model** `Sph`.",
            "Mantenha **Use LCZ as drift** marcado e defina o destino de **Table (CSV)**.",
            "Clique em **Run**.",
        ],
        "result": "CSV com uma linha por estação e passo temporal: observado, previsto, resíduo, RMSE e MAE. Resuma RMSE e MAE por tempo ou estação para ver onde a interpolação erra mais; valores menores indicam melhor precisão nas unidades da variável.",
    },
    "lcz_interp_eval_plus": {
        "summary": "Valida por cruzamento a interpolação por aprendizado de máquina (Random Forest ou OLS com UCP) e reporta a precisão por estação.",
        "when": "Use para verificar se os preditores extras de **Interpolate with machine learning + UCP** melhoram de fato as previsões. Mantenha **Leave-one-out cross-validation** marcado ou desmarque para hold-out.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Model** `rf`, **Leave-one-out cross-validation** marcado e **Trees (rf)** `200`.",
            "Defina **Temporal resolution** `hour` e o destino de **Table (CSV)**.",
            "Clique em **Run**.",
        ],
        "result": "CSV com observado, previsto, resíduo, RMSE, MAE e R² por estação e grupo. Compare com a avaliação da krigagem no mesmo período; menor RMSE e maior R² ajudam, mas não garantem desempenho uniforme em toda a área.",
    },
    "lcz_variogram": {
        "summary": "Calcula o semivariograma empírico das estações e ajusta um modelo teórico que descreve como a semelhança diminui com a distância.",
        "when": "Use antes da krigagem para entender a correlação espacial e escolher o modelo de variograma. O cálculo usa as coordenadas das estações; a resolução espacial não é usada. Escolha `Sph`, `Exp`, `Gau` ou `Ste`.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Model** `Sph` e **Lags** `20`; deixe **Max distance (m, 0 = auto)** em `0` para usar o percentil 90 das distâncias entre estações.",
            "Defina os destinos de **Table (CSV)** e **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "CSV com a semivariância empírica por intervalo de distância e figura com o modelo ajustado. Um alcance curto indica que estações próximas só são parecidas em distâncias curtas; um alcance longo favorece interpolar em vazios maiores.",
    },
    "lcz_plot_interp": {
        "summary": "Gera um mapa cartográfico de um raster interpolado, com unidades, paleta, legenda, barra de escala e seta de norte.",
        "when": "Use depois de **Interpolate air temperature** ou **Interpolate with machine learning + UCP** para transformar o GeoTIFF em um mapa limpo para relatório. Escolha uma paleta adequada à variável e segura para deficiência de visão de cores.",
        "steps": [
            "Conecte o GeoTIFF interpolado em **Interpolated raster**.",
            "Defina **Palette** como `muted` (adequada para temperatura), preencha **Units** com `°C` e, se quiser, **Title** e **caption**.",
            "Marque **Facet bands** para mostrar cada passo temporal em painéis, ou deixe desmarcado para mapear a banda selecionada.",
            "Defina o destino de **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "Mapa com legenda ou barra de cores, barra de escala e seta de norte. Barra de escala e seta são omitidas em CRS geográfico ou sem georreferência; o mapa continua sendo desenhado.",
    },

    # ------------------------------------ 9. Métricas climáticas e conforto
    "lcz_dtr": {
        "summary": "Calcula a Amplitude Térmica Diurna (DTR = máxima diária menos mínima diária) em cada estação e compara entre classes LCZ.",
        "when": "Use com temperatura do ar em resolução subdiária (por exemplo, horária) para que cada dia tenha máxima e mínima. Com poucas observações por dia, a DTR pode ser subestimada. Deixe **Split by** vazio para uma distribuição, ou use `season` ou `month`.",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Temporal resolution** `day` e **Split by** vazio (ou `season`).",
            "Escolha **Figure style** e os destinos de **Table (CSV)** e **Figure (PNG)** e clique em **Run**.",
        ],
        "result": "CSV com uma linha por estação e dia e um gráfico de caixas da DTR agrupada por classe LCZ. Classes construídas (1 a 10) e naturais (11 a 17) são distinguidas no gráfico. DTR maior significa maior variação entre dia e noite.",
    },
    "lcz_degree_hours": {
        "summary": "Acumula graus-hora de refrigeração ou aquecimento por estação e classe LCZ em relação a uma temperatura-base (padrão 18 °C).",
        "when": "Use para medir exposição ao calor (refrigeração) ou ao frio (aquecimento) em diferentes classes LCZ. O cálculo assume observações horárias; com outro intervalo, cada linha conta como um passo, então confira a contagem de amostras. Defina **Base temperature** e **Type** (`cooling` ou `heating`).",
        "steps": [
            "Conecte o mapa LCZ e as estações de Berlim e escolha os campos de data, variável e estação.",
            "Mantenha **Base temperature (C)** em `18` e **Type** como `cooling` (use `heating` para HDH).",
            "Se quiser, defina **Split by** como `season` e os destinos de **Table (CSV)**, **Totals (CSV)** e **Figure (PNG)**.",
            "Clique em **Run**.",
        ],
        "result": "Tabela por estação e período, totais opcionais e figura comparando classes LCZ. Graus-hora de refrigeração sobem quando T fica acima da base; graus-hora de aquecimento sobem quando T fica abaixo.",
        "watch": "Os valores são somas por observação. Se os dados forem de 3 em 3 horas, por exemplo, o total não corresponde a graus-hora de relógio sem correção.",
    },
    "lcz_utci": {
        "summary": "Calcula o Universal Thermal Climate Index (UTCI) a partir de temperatura do ar, vento, umidade relativa e temperatura média radiante.",
        "when": "Use para comparar conforto térmico externo entre classes LCZ. Cada entrada obrigatória pode ser um raster ou um valor constante. O vento é medido a 10 m em m/s e a umidade relativa em %. Sem **Mean radiant temperature**, ela é estimada pelo fator de visão do céu da classe LCZ quando há mapa LCZ; sem mapa, assume-se igual à temperatura do ar. A implementação é uma aproximação polinomial simplificada, não uma avaliação UTCI certificada.",
        "steps": [
            "Conecte um raster de temperatura do ar em **Air temperature (C)** e um raster de vento em **Wind speed (m/s)**; preencha **Relative humidity (%)** com uma constante, por exemplo `60`.",
            "Deixe **Mean radiant temperature** vazio e, se quiser, conecte o mapa LCZ para estimar a temperatura radiante pelo fator de visão do céu.",
            "Defina **Output** como `index` para um mapa contínuo de UTCI ou `category` para classes de estresse. Escolha **Figure style** e os destinos.",
            "Clique em **Run**.",
        ],
        "result": "Raster UTCI (somente quando há ao menos uma entrada raster) e figura. Valores são temperaturas equivalentes em °C; categorias vão de estresse por frio a estresse por calor. Use para comparar cenários ou classes LCZ, não como substituto de um cálculo UTCI operacional completo.",
    },
    "lcz_anthropogenic_heat": {
        "summary": "Estima o fluxo de calor antropogênico (QF, W/m²) por pixel a partir das classes LCZ, com valores de literatura ou balanço de energia.",
        "when": "Use para mapear emissões de calor humano a partir de um mapa LCZ sem dados de consumo de energia. O método `simple` usa as faixas de literatura por classe LCZ (seus pontos médios). O método `detailed` combina morfologia LCZ (fração de superfície construída, fração impermeável e altura dos elementos de rugosidade) em uma estimativa de balanço de energia.",
        "steps": [
            "Conecte o mapa LCZ em **LCZ map**.",
            "Defina **Method** como `simple` (ou `detailed` para a estimativa baseada em morfologia).",
            "Escolha **Figure style** e os destinos de **Heat flux raster** e **Figure (PNG)**.",
            "Clique em **Run**.",
        ],
        "result": "GeoTIFF de QF em W/m² alinhado ao mapa LCZ, além de uma figura. Pixels sem dado (classe 0) recebem QF = 0 e ficam fora das estatísticas. São estimativas por classe, não emissões medidas.",
    },

    # ----------------------------------------------------------- 10. Seca
    "lcz_climate_compute_spi": {
        "summary": "Calcula o Standardised Precipitation Index (SPI) em uma ou mais escalas de acumulação a partir de uma tabela mensal de chuva.",
        "when": "Use depois de montar uma tabela mensal com data, chuva e, de preferência, uma coluna de local/grupo (por exemplo, um código por cidade ou estação). Escalas comuns são 1, 3, 6 e 12 meses. Defina um período de referência se a série for longa o bastante; a WMO recomenda pelo menos 30 anos para um ajuste estável.",
        "steps": [
            "Prepare uma tabela com data mensal, chuva em mm e código de local; conecte-a em **Monthly observations table**.",
            "Escolha **Date field**, **Rainfall field (mm)** e **Group/location field (optional)**. Deixe o grupo vazio apenas se a tabela descrever um único local.",
            "Mantenha **Scales** em `1,3,6,12` e, se quiser, preencha **Reference start** e **Reference end** (por exemplo, `1991-01-01` a `2020-12-31`).",
            "Defina o destino de **SPI table (CSV)** e clique em **Run**.",
        ],
        "result": "CSV com as colunas originais e uma coluna SPI por escala. Valores negativos indicam condição mais seca que a referência; positivos, mais úmida. Cerca de -1 é moderadamente seco, -1,5 severamente seco e -2 ou menos extremamente seco. Mantenha o mesmo período de referência ao comparar locais ou períodos.",
        "watch": "O ajuste gama exige um mínimo de observações por grupo (`Minimum observations`, padrão 24). Séries curtas ou com muitos meses faltantes geram valores vazios.",
    },
    "lcz_climate_compute_spei": {
        "summary": "Calcula o Standardised Precipitation-Evapotranspiration Index (SPEI) a partir de chuva mensal e evapotranspiração potencial (PET).",
        "when": "Use SPEI no lugar do SPI quando temperatura e demanda hídrica importam. Com **PET method** `column`, informe uma coluna mensal de PET em mm. Com `thornthwaite`, informe temperatura média mensal em °C e o LCZ4py deriva a PET. Uma coluna de local/grupo é recomendada quando a tabela tem vários lugares.",
        "steps": [
            "Prepare uma tabela mensal com data, chuva (mm), temperatura média (°C) e código de local; conecte-a em **Monthly observations table**.",
            "Escolha **Date field**, **Rainfall field (mm)** e **Group/location field (optional)**.",
            "Defina **PET method** como `thornthwaite` e escolha **Temperature field (C)**. Para o método `column`, escolha **PET field (mm)**.",
            "Mantenha **Scales** em `1,3,6,12`, ajuste o período de referência se quiser, defina o destino de **SPEI table (CSV)** e clique em **Run**.",
        ],
        "result": "CSV com as colunas originais e uma coluna SPEI por escala. Valores negativos indicam déficit hídrico em relação à referência; positivos, excedente. O SPEI responde à chuva e à demanda evaporativa, então pode diferir do SPI em climas em aquecimento.",
    },
}
