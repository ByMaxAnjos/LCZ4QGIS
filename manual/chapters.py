"""Textos narrativos do manual do LCZ4QGIS (pt-BR)."""
from __future__ import annotations

from html import escape

import data as manual_data


def fig(src, alt, caption, cls="", width=None):
    style = ' style="max-width:%dpx"' % width if width else ""
    return (
        '<figure class="figure %s"%s><img src="%s" alt="%s">'
        '<figcaption>%s</figcaption></figure>' % (cls, style, src, escape(alt), caption))


def note(kind, title, body):
    return (
        '<aside class="note note-%s"><div class="note-title">%s</div>'
        '<div class="note-body">%s</div></aside>' % (kind, title, body))


def code(label, text):
    return (
        '<div class="code-card"><div class="code-head"><span>%s</span>'
        '<button class="copy-btn" type="button" data-copy>Copiar</button></div>'
        '<pre><code>%s</code></pre></div>' % (escape(label), escape(text)))


def table(headers, rows, cls=""):
    head = "".join("<th>%s</th>" % h for h in headers)
    body = "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows)
    return '<div class="table-wrap"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, head, body)


# --------------------------------------------------------------------------
# Comece aqui
# --------------------------------------------------------------------------
SOBRE = """
<p class="lede">Este manual reúne o que é necessário para usar o LCZ4QGIS em trabalhos reais: instalar e configurar o ambiente, entender os dados de entrada, executar os 41 algoritmos, interpretar as saídas e reconhecer os limites de cada método.</p>

<p>O LCZ4QGIS é um plugin de Processamento do QGIS desenvolvido por Max Anjos. Ele leva ao QGIS as funções da biblioteca Python <a href="https://github.com/ByMaxAnjos/LCZ4py">LCZ4py</a>, que por sua vez reimplementa em Python o pacote R <a href="https://github.com/ByMaxAnjos/LCZ4r">LCZ4r</a>. O manual foi escrito para a versão <strong>0.2.0</strong> do plugin e para o LCZ4py <strong>0.2.0</strong> ou superior.</p>

<p>O texto foi organizado para quem trabalha com dados urbanos e climáticos, sem exigir programação. Quem já usa o QGIS pode começar pelo primeiro mapa e voltar às seções conceituais quando surgir uma dúvida. Quem vem do LCZ4r ou do LCZ4py encontra na referência a correspondência entre cada ferramenta do QGIS e a função Python de origem.</p>

<h3>Como o manual está organizado</h3>
<ul>
  <li><strong>Primeiros passos</strong>: instalação, configuração do ambiente e um mapa LCZ completo em poucos minutos.</li>
  <li><strong>Fundamentos</strong>: classes LCZ, mapas, dados de estações, grades, CRS e a diferença entre temperatura do ar, LST, ICU e SUHI.</li>
  <li><strong>Trilhas de aprendizagem</strong>: oito roteiros com dados e valores de exemplo, do mapa básico à seca e à interpolação.</li>
  <li><strong>Referência</strong>: as 41 ferramentas, com finalidade, todos os parâmetros de entrada e avançados, parâmetros gerados em cada saída, exemplos no QGIS e links para código-fonte e cadernos de LCZ4py.</li>
  <li><strong>Uso avançado</strong>: lote, Model Designer, linha de comando, console Python, relatórios, solução de problemas e boas práticas.</li>
  <li><strong>Apêndices</strong>: glossário, referências, matriz de ferramentas, famílias de parâmetros e nomes das classes.</li>
</ul>

<h3>Convenções</h3>
<p>Os nomes de campos da interface aparecem em <strong>negrito</strong>, como <strong>City</strong> ou <strong>LCZ map</strong>, porque a interface do plugin está em inglês. Valores, caminhos, nomes de funções e trechos de código aparecem em <code>fonte monoespaçada</code>. Onde o texto diz “clique em <strong>Run</strong>”, o mesmo botão pode aparecer traduzido na sua instalação do QGIS.</p>

<p>Os nomes das classes LCZ seguem a terminologia adotada pelo LCZ4r e pela literatura publicada em português. A classe G (código 17), por exemplo, é chamada de <strong>Corpos d'água</strong>, e não apenas “água”, porque descreve uma cobertura da superfície. A grafia em inglês de Stewart e Oke (2012) é mantida na tabela de classes para facilitar a comparação com artigos e com as legendas geradas pelo LCZ4py.</p>
"""

APRESENTACAO = """
<p>O LCZ4QGIS reúne 41 algoritmos de Processamento em nove grupos. Cada algoritmo executa uma função do LCZ4py em um ambiente Python separado e devolve ao QGIS arquivos prontos para visualização e análise: GeoTIFF, GeoPackage, CSV, PNG e relatórios HTML.</p>

<p>A lista cobre aquisição de mapas LCZ, estatísticas de área, parâmetros morfológicos, Parâmetros do Dossel Urbano (UCP), imagens de satélite, índices espectrais, dados climáticos em grade, séries temporais de estações, ilha de calor urbana, interpolação espacial, conforto térmico, calor antropogênico e índices de seca.</p>

<h3>Por que o LCZ4py roda em outro Python</h3>
<p>O QGIS 3.x embute Python 3.9, enquanto o LCZ4py exige Python 3.10 ou superior e versões próprias de bibliotecas como GDAL, rasterio, xarray e scikit-learn. Instalar o LCZ4py dentro do Python do QGIS quebraria dependências do próprio QGIS em muitos sistemas.</p>

<p>O plugin evita esse conflito. Cada execução monta um arquivo JSON com os parâmetros, chama o <code>runner.py</code> no interpretador externo escolhido por você, acompanha o progresso e devolve os arquivos gerados. O QGIS nunca importa o LCZ4py. Por isso a mesma ferramenta funciona na caixa de ferramentas, em lote, no Model Designer, na linha de comando e no console Python.</p>

<div class="flow" role="img" aria-label="Fluxo de execução: QGIS envia um trabalho JSON ao runner no Python externo, que executa o LCZ4py e grava os arquivos de saída.">
  <div class="flow-node"><span class="flow-k">QGIS</span><b>Algoritmo de Processamento</b><small>coleta parâmetros, valida e grava job.json</small></div>
  <div class="flow-arrow" aria-hidden="true">→</div>
  <div class="flow-node"><span class="flow-k">Python externo</span><b>runner.py + LCZ4py</b><small>executa a função em Python 3.10+</small></div>
  <div class="flow-arrow" aria-hidden="true">→</div>
  <div class="flow-node"><span class="flow-k">Resultados</span><b>GeoTIFF · GeoPackage · CSV · PNG</b><small>e relatório HTML, quando aplicável</small></div>
</div>

<p>O ambiente externo pode ser criado pelo próprio plugin com o gerenciador <code>uv</code> ou pode ser um Python que você já mantém com conda, venv ou instalação do sistema. A escolha fica em <em>Settings › Options › LCZ4QGIS</em>. O capítulo de instalação detalha os dois caminhos.</p>

<h3>O que você encontra no plugin</h3>
""" + table(
    ["Grupo", "O que resolve", "Exemplos de ferramentas"],
    [
        ["1 · LCZ maps", "Obter mapas LCZ prontos ou do LCZ Generator.", "Get LCZ map (global), Get LCZ map (LCZ Generator)"],
        ["2 · Visualisation and area", "Mapear, calcular áreas e comparar variáveis entre classes.", "Plot LCZ map, Calculate area per LCZ class, Plot LCZ vs. continuous variable"],
        ["3 · Morphological parameters", "Obter parâmetros LCZ da literatura e UCP observados.", "Get LCZ parameters, Get Urban Canopy Parameters"],
        ["4 · Remote sensing", "Baixar LST e imagens Sentinel-2/Landsat; calcular índices.", "Get land surface temperature, Get Planetary Computer imagery, Compute spectral indices"],
        ["5 · Gridded climate and environment", "Trazer altura de dossel, chuva, clima, seca e poluição para a grade LCZ.", "Get canopy height, CHIRPS rainfall, ERA5-Land, PDSI, GHAP, MERRA-2, Statistics of a gridded stack"],
        ["6 · Time series and anomalies", "Analisar séries e anomalias de estações.", "LCZ time series, Temperature anomalies per LCZ, Anomaly map"],
        ["7 · Urban heat island", "Calcular ICU de dossel e ICU de superfície.", "Air UHI intensity, Surface UHI (LST-based)"],
        ["8 · Interpolation and geostatistics", "Interpolar, validar e mapear superfícies.", "Variogram, Interpolate air temperature, Evaluate interpolation, Plot interpolated map"],
        ["9 · Climate metrics, comfort and drought indices", "Calcular DTR, graus-hora, UTCI, calor antropogênico, SPI e SPEI.", "Diurnal temperature range, Degree hours, Thermal comfort (UTCI), Anthropogenic heat flux, SPI, SPEI"],
    ],
)

APRESENTACAO += """
<h3>O que o plugin não faz</h3>
<p>Algumas expectativas comuns não correspondem ao escopo desta versão. Vale conhecê-las antes de planejar o trabalho.</p>
<ul>
  <li>Os 34 parâmetros de <strong>Get LCZ parameters</strong> são valores de referência por classe LCZ, não medições de cada edifício ou rua. Para forma urbana observada, use <strong>Get Urban Canopy Parameters</strong>.</li>
  <li>As figuras são PNG estáticas geradas pelo renderizador nativo do LCZ4py. O renderizador interativo Plotly não é exposto no plugin.</li>
  <li>O UTCI usa uma aproximação polinomial simplificada. Serve para comparar classes e cenários, não como laudo certificado de conforto térmico.</li>
  <li>O plugin não substitui decisões metodológicas: escolha de fonte de LST, período de referência, método de interpolação e validação continuam sob sua responsabilidade.</li>
  <li>A interface do plugin está em inglês. As mensagens geradas pelo próprio LCZ4py seguem o idioma do QGIS quando disponível (inglês, português, espanhol e chinês).</li>
</ul>
"""

INSTALACAO = """
<p>A instalação tem duas partes: colocar o plugin no QGIS e apontar um ambiente Python com LCZ4py. A segunda etapa é a que costuma exigir atenção, porque o LCZ4py não pode ser instalado no Python interno do QGIS.</p>

<h3>Requisitos</h3>
""" + table(
    ["Componente", "Requisito", "Observação"],
    [
        ["QGIS", "3.34 ou superior", "Compatível com Qt5 e Qt6. O manual foi escrito e testado em QGIS 3.38."],
        ["LCZ4py", "0.2.0 ou superior", "Instalado em um Python 3.10+ separado do QGIS."],
        ["Ambiente gerenciado", "uv instalado", "Cria automaticamente um Python 3.12 dentro do perfil do QGIS."],
        ["Internet", "Acesso HTTPS", "Necessário para baixar mapas, imagens e dados climáticos; credenciais só para CDS e Earthdata."],
        ["Espaço em disco", "Variável", "Mapas recortados são pequenos; UCP, LST e dados em grade podem ocupar centenas de MB."],
    ],
) + """
<p>Você não precisa de Python instalado no sistema se escolher o ambiente gerenciado. Também não precisa de conta para a maioria das ferramentas. Apenas o ERA5-Land global (CDS API) e o MERRA-2 (Earthdata Login) pedem credenciais.</p>

<h3>Instalar o plugin</h3>
<ol>
  <li>Abra <em>Plugins › Manage and Install Plugins…</em>, procure por <strong>LCZ4QGIS</strong> e clique em <strong>Install</strong>. Se o plugin ainda não estiver publicado no repositório oficial, use a opção <em>Install from ZIP</em> com o arquivo <code>lcz4qgis-0.2.0.zip</code> da página de releases.</li>
  <li>Confirme que a caixa de <strong>LCZ4QGIS</strong> está marcada e feche o gerenciador de plugins.</li>
  <li>Na primeira carga, o QGIS pode exibir uma mensagem lembrando que o ambiente LCZ4py ainda não foi configurado. Ela é esperada.</li>
</ol>

<p>Para desenvolvimento, o repositório pode ser ligado diretamente à pasta de plugins do perfil:</p>
""" + code("Terminal (macOS/Linux)", '''ln -s "$PWD/lcz4qgis" \\
  "$HOME/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/lcz4qgis"''') + """
<p>No Windows, crie a ligação com <code>mklink /D</code> ou copie a pasta <code>lcz4qgis</code> para <code>%APPDATA%\\QGIS\\QGIS3\\profiles\\default\\python\\plugins\\</code>.</p>

<h3>Configurar o ambiente LCZ4py</h3>
<p>Abra <em>Settings › Options › LCZ4QGIS</em>. A página tem duas formas de escolha e uma barra de verificação. O tema claro ou escuro do QGIS é respeitado.</p>
""" + '<div class="figure-pair">' + fig("assets/settings-light.png", "Página LCZ4QGIS em Settings › Options com o ambiente gerenciado selecionado, campo Package source e botão Install / update LCZ4py.", "A página de configurações no tema claro do QGIS. A faixa no topo reproduz as 17 cores LCZ usadas nos mapas.") + fig("assets/settings-dark.png", "A mesma página de configurações no tema escuro do QGIS.", "A mesma página no tema escuro. O plugin detecta o tema pelo palette do QGIS e ajusta contraste e fundos.") + '</div>' + """

<h4>Opção A: ambiente gerenciado com uv</h4>
<ol>
  <li>Instale o <a href="https://docs.astral.sh/uv/">uv</a> e deixe-o disponível no PATH. Na página de configurações, o plugin informa se encontrou o executável.</li>
  <li>Mantenha <strong>Managed environment</strong> selecionado. Em <strong>Package source</strong>, o valor padrão é <code>LCZ4py&gt;=0.2</code>, que instala a versão publicada no PyPI. Também é aceito um endereço Git (<code>git+https://…</code>) ou o caminho de uma pasta local do LCZ4py.</li>
  <li>Clique em <strong>Install / update LCZ4py</strong>. O plugin cria um ambiente Python 3.12 no perfil do QGIS e instala o LCZ4py com o uv.</li>
  <li>Acompanhe o progresso na barra de tarefas do QGIS. Em caso de falha, abra <em>Log Messages › LCZ4QGIS</em> para ver a saída completa do instalador.</li>
</ol>
<p>O ambiente fica dentro do perfil do QGIS, não no sistema. Atualizações do QGIS não o removem. Para trocar a versão do LCZ4py, altere o <strong>Package source</strong> e clique novamente em <strong>Install / update LCZ4py</strong>.</p>

<h4>Opção B: Python existente</h4>
<ol>
  <li>Crie ou escolha um ambiente Python 3.10 ou superior com o LCZ4py instalado, por exemplo com conda, venv ou pipx.</li>
  <li>Selecione <strong>Existing Python</strong>, clique em <strong>Python executable</strong> e aponte para o interpretador, não para o atalho do ambiente. Em macOS e Linux costuma ser algo como <code>…/envs/lcz4py/bin/python</code>; no Windows, <code>…\\envs\\lcz4py\\python.exe</code>.</li>
  <li>Clique em <strong>Check environment</strong>.</li>
</ol>
<p>A barra de status mostra o resultado. Quando tudo está correto, aparece <code>Ready — Python 3.12.x · LCZ4py 0.2.x</code> com um ponto verde. Se aparecer <code>Not ready</code>, a mensagem indica se o problema é caminho inexistente, falha de importação ou versão sem o LCZ4py.</p>
""" + note("dica", "Qual opção escolher",
          "O ambiente gerenciado evita conflitos e é a recomendação para a maioria dos usuários. Use um Python existente quando você já precisa controlar versões de bibliotecas, trabalha sem acesso ao PyPI ou quer compartilhar o mesmo ambiente com o LCZ4py em scripts e notebooks. Em ambos os casos, o QGIS continua usando o próprio Python 3.9 sem alterações.") + """

<h3>Credenciais e autenticação</h3>
<p>Duas ferramentas precisam de conta externa. O QGIS guarda essas credenciais criptografadas no sistema de autenticação, e os algoritmos recebem apenas o nome da configuração.</p>
""" + table(
    ["Serviço", "Ferramenta", "O que cadastrar na configuração do QGIS"],
    [
        ["Copernicus CDS API", "ERA5-Land monthly on the LCZ grid (global, CDS API)", "Autenticação básica. Use qualquer usuário, por exemplo <code>cds</code>, e coloque a chave da API do CDS no campo de senha."],
        ["NASA Earthdata Login", "Air pollution (MERRA-2) on the LCZ grid", "Autenticação básica com o seu usuário e senha do Earthdata."],
    ],
) + """
<p>Para criar a configuração, abra <em>Settings › Options › Authentication</em>, clique no sinal de mais, escolha o tipo <strong>Basic authentication</strong>, dê um nome descritivo (por exemplo <code>CDS-key</code> ou <code>Earthdata</code>) e salve. Depois selecione essa configuração no campo <strong>CDS credentials</strong> ou <strong>Earthdata credentials</strong> na ferramenta correspondente.</p>
""" + note("atencao", "Onde fica a chave do CDS",
          "A chave do CDS é obtida em <a href='https://cds.climate.copernicus.eu/how-to-api'>cds.climate.copernicus.eu/how-to-api</a>, na página do seu perfil. Ela não é a senha da conta do site. O campo de usuário da configuração do QGIS não é usado pelo plugin para o CDS; apenas a senha é lida.") + """

<h3>Cache, atualizações e remoção</h3>
<p>O LCZ4py guarda limites geocodificados, mapas recortados, pilhas de satélite, grades climáticas e UCP em <code>~/.lcz4r_cache</code>. Reexecutar uma ferramenta com os mesmos parâmetros costuma ser rápido porque os arquivos já estão no cache. Esse cache não é um backup: resultados que você pretende guardar devem ficar na pasta do projeto.</p>
<p><strong>Clear LCZ4py cache</strong>, no grupo <em>1 - LCZ maps</em>, apaga os limites de área de estudo (<code>study_area_*</code>) e os mapas recortados (<code>clipped_*</code>) da raiz do cache. Pilhas de LST, grades climáticas e UCP não são removidas por essa ferramenta; apague os arquivos ou subpastas correspondentes manualmente se precisar. Para atualizar o LCZ4py, repita o passo de instalação na página de configurações ou aponte o <strong>Package source</strong> para a nova versão. Para remover o plugin, desinstale-o em <em>Manage and Install Plugins</em>; o ambiente gerenciado e o cache permanecem no perfil até serem apagados manualmente.</p>
"""

PRIMEIROS_PASSOS = """
<p>Este roteiro produz um mapa LCZ e um mapa pronto para publicação usando só a caixa de ferramentas de Processamento. Tempo estimado: cinco minutos, sem contar o download inicial do mapa.</p>

<ol class="steps">
  <li><strong>Abra a caixa de ferramentas.</strong> Use <em>Processing › Toolbox</em> e expanda o grupo <strong>LCZ4QGIS</strong>.</li>
  <li><strong>Escolha o mapa.</strong> Abra <em>1 - LCZ maps › Get LCZ map (global)</em>.</li>
  <li><strong>Informe a cidade.</strong> No campo <strong>City</strong>, digite <code>Berlin</code>. Deixe <strong>...or area of interest (polygons)</strong> vazio. Nomes com país reduzem ambiguidades: <code>Berlin, Germany</code> ou <code>São Paulo, Brazil</code>.</li>
  <li><strong>Defina a saída.</strong> Em <strong>LCZ map</strong>, escolha uma pasta do seu projeto e um nome como <code>berlim_lcz.tif</code>.</li>
  <li><strong>Execute.</strong> Clique em <strong>Run</strong>. O painel de log mostra o andamento, e o mapa é adicionado ao QGIS com as cores LCZ.</li>
  <li><strong>Gere uma figura.</strong> Abra <em>2 - Visualisation and area › Plot LCZ map</em>, conecte o GeoTIFF recém-criado em <strong>LCZ map</strong>, defina <strong>Title</strong>, escolha <strong>Figure style</strong> e salve o PNG em <strong>Figure (PNG)</strong>.</li>
</ol>
""" + fig("assets/vaduz-map.png", "Mapa LCZ de Vaduz, Liechtenstein, com legenda de classes, cores oficiais e crédito no rodapé.", "Exemplo de saída de <strong>Plot LCZ map</strong> para Vaduz, Liechtenstein, gerada com LCZ4py 0.2.0 sobre o produto global. O mapa tem CRS geográfico, então a barra de escala é omitida.", width=760) + """
<p>Se o mapa não aparecer, confira se o ambiente está marcado como <em>Ready</em> na página de configurações e veja o painel de log da ferramenta. Os erros mais comuns estão na seção de <a href="#solucao">solução de problemas</a>.</p>
<p>Para medir quanto cada classe ocupa, repita o processo com <strong>Calculate area per LCZ class</strong>, usando o mesmo GeoTIFF. O resultado traz uma tabela CSV, um gráfico e, se você preencher <strong>Report (HTML)</strong>, um relatório com os dois incorporados.</p>
"""

# --------------------------------------------------------------------------
# Fundamentos
# --------------------------------------------------------------------------
FUNDAMENTOS = """
<p>Esta seção reúne os conceitos que aparecem em várias ferramentas. Se você já conhece o esquema LCZ, vale a pena revisar as diferenças entre temperatura do ar, LST e as duas formas de ilha de calor, porque elas determinam qual ferramenta usar e como ler o resultado.</p>

<h3 id="classes-lcz">O esquema LCZ</h3>
<p>As Zonas Climáticas Locais (Local Climate Zones, LCZ) foram propostas por Stewart e Oke (2012) para substituir descrições vagas como “urbano”, “subúrbio” ou “rural” por 17 classes definidas pela morfologia e cobertura da superfície. Cada classe reúne um conjunto típico de propriedades: altura e espaçamento das edificações, fração de superfície construída, impermeável e permeável, cobertura arbórea, fator de visão do céu, rugosidade e propriedades térmicas.</p>
<p>As classes 1 a 10 são tipos construídos. As classes 11 a 17 são tipos de cobertura da terra e também podem ser escritas como A a G, notação usada no produto global e em parte da literatura. O código numérico é o que aparece nos rasters; a letra é uma equivalência. Todos os mapas gerados pelo plugin usam a mesma paleta oficial e a mesma ordem.</p>
""" + table(
    ["Código", "A-G", "Classe", "Nome oficial (EN)", "Cor", "Descrição curta"],
    [
        ['<span class="chip" style="background:%s"></span> <strong>%s</strong>' % (c[2], c[0]),
         c[1], c[3], c[4], '<code>%s</code>' % c[2], c[5]]
        for c in manual_data.LCZ_CLASSES
    ],
    cls="class-table",
) + note("nota", "Nomes em português",
          "A tabela segue a nomenclatura publicada adotada pelo LCZ4r. A classe G aparece como <strong>Corpos d'água</strong>, e não como “água”, porque nomeia uma cobertura (rios, lagos, reservatórios, lagoas e faixa costeira). Em artigos em inglês, use os nomes oficiais da coluna English. A referência completa está em Stewart e Oke (2012).") + """

<h3>De onde vêm os mapas LCZ</h3>
<p>O plugin não classifica imagens nem treina modelos de LCZ. Ele baixa mapas já produzidos e recorta para a sua área. Há quatro origens disponíveis, cada uma com cobertura e finalidade diferentes.</p>
""" + table(
    ["Produto", "Cobertura", "Ferramenta", "Quando usar"],
    [
        ["Mapa LCZ global", "Global", "Get LCZ map (global)", "Ponto de partida para qualquer cidade; produto de Demuzere et al. (2022)."],
        ["Mapa LCZ europeu", "Europa", "Get LCZ map (Europe, 100 m)", "Estudos na Europa que pedem o produto regional de 100 m."],
        ["Mapa LCZ CONUS", "Estados Unidos contíguos", "Get LCZ map (contiguous USA, CONUS)", "Estudos nos 48 estados contíguos."],
        ["Mapa do LCZ Generator", "Onde houver submissão", "Get LCZ map (LCZ Generator)", "Mapas próprios criados no WUDAPT LCZ Generator, a partir do ID da factsheet."],
    ],
) + """
<p>Os três primeiros são produtos prontos. O LCZ Generator é uma aplicação do WUDAPT que transforma áreas de treinamento enviadas por você em um mapa com avaliação de acurácia e factsheet pública. Se o seu objetivo é um mapa próprio para uma cidade, o caminho usual é criar as áreas de treinamento no LCZ Generator, baixar o mapa pelo plugin e seguir com as análises.</p>

<h3>Como o plugin lê um raster LCZ</h3>
<p>Um mapa LCZ no plugin é um GeoTIFF de banda única com valores inteiros de 1 a 17. O valor 0 indica ausência de dado, e não uma classe. O GeoTIFF mantém o CRS e a transformação do produto de origem; o recorte para uma cidade preserva a grade original.</p>
<p>Os mapas globais e regionais têm resolução de cerca de 100 m por pixel. Isso é adequado para padrões de bairro e de cidade, mas é mais grosseiro do que a escala de uma rua ou de uma estação meteorológica. Quando uma estação é associada a uma classe LCZ, o plugin usa o valor do pixel que contém as coordenadas da estação. Esta é a mesma regra para séries temporais, anomalias, ICU e interpolação.</p>
""" + note("atencao", "Um pixel, uma classe",
          "A classe LCZ de uma estação depende do pixel de 100 m onde ela cai e da qualidade do mapa. Uma estação em um parque pequeno pode ser classificada como uma classe construída se o parque não ocupar pixels suficientes. Sempre vale conferir no mapa as classes atribuídas às estações antes de interpretar diferenças entre grupos.") + """

<h3>Dados de estação</h3>
<p>As ferramentas de séries temporais, anomalias, ICU, interpolação, DTR, graus-hora e conforto térmico usam observações de estações. O plugin aceita uma camada de pontos ou uma tabela, com os campos escolhidos por você. Quando a camada não tem geometria de ponto, latitude e longitude podem vir de dois campos numéricos nos parâmetros avançados.</p>
""" + table(
    ["Papel no plugin", "Exemplo no arquivo de Berlim", "O que precisa conter"],
    [
        ["Data e hora", "<code>date</code>", "Data com hora quando a análise for horária ou diária; texto ISO ou campo de data/hora."],
        ["Valor observado", "<code>airT</code>", "Variável numérica, como temperatura do ar em °C."],
        ["Identificador da estação", "<code>station</code>", "Texto ou número único por estação; usado também nas listas manuais de urbano/rural."],
        ["Latitude e longitude", "<code>Latitude</code>, <code>Longitude</code>", "Obrigatórias apenas quando a entrada é tabela ou camada sem pontos; em graus decimais (graus negativos para sul e oeste)."],
    ],
) + code("Exemplo de linhas do arquivo lcz_data_berlin.csv", """id,date,station,airT,Latitude,Longitude
806404,2019-01-01 00:00:00,airportthf,8.5,52.4675,13.4021
806405,2019-01-01 00:00:00,airporttxl,7.9,52.5644,13.3088""") + """
<p>O conjunto de exemplo usado nos cadernos do LCZ4py tem 23 estações em Berlim e arredores, com temperatura do ar horária entre 2019 e 2020. Ele está disponível em <a href="https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv">lcz_data_berlin.csv</a> e serve para testar as ferramentas antes de usar seus próprios dados.</p>
<p>As ferramentas agregam as observações por estação e por passo temporal antes de comparar classes. Estações sem coordenadas válidas, fora do raster ou em pixels sem dado não entram na análise. O QGIS lida com a reprojeção ao exportar a camada, mas conferir se as estações estão dentro do mapa LCZ continua sendo necessário.</p>

<h3>Grades, CRS e reamostragem</h3>
<p>Boa parte das análises compara um raster LCZ com outro raster: LST, chuva, ERA5, PDSI, poluição, índices espectrais ou UCP. O plugin foi projetado para que esses produtos fiquem alinhados ao mapa LCZ: as ferramentas de aquisição recortam e reamostram os dados para a grade do mapa informado. Por isso, use sempre como entrada o GeoTIFF gerado por uma ferramenta do plugin, e não um arquivo externo com outra grade.</p>
<p>Quando a reamostragem é escolhida, <code>average</code> é o padrão para variáveis contínuas, <code>bilinear</code> suaviza e <code>nearest</code> preserva códigos categóricos. Em mapas geográficos (latitude/longitude), as ferramentas de figura omitem a barra de escala e as distâncias não são métricas. O cálculo de área por classe do LCZ4py compensa a latitude em rasters geográficos, mas, para medidas de distância, escala ou outras contas planas, prefira um CRS projetado.</p>

<h3>Temperatura do ar, LST, ICU e SUHI</h3>
<p>Quatro grandezas aparecem o tempo todo nos textos e ferramentas. Elas não são intercambiáveis.</p>
""" + table(
    ["Grandeza", "O que mede", "Fonte típica", "Ferramentas relacionadas"],
    [
        ["Temperatura do ar (dossel)", "Temperatura a cerca de 2 m acima do solo, dentro da camada de dossel urbano.", "Estações meteorológicas.", "Air UHI intensity, LCZ time series, Temperature anomalies, Evaluate interpolation"],
        ["LST", "Temperatura da superfície (solo, telhado, vegetação, água), uma medida da “pele” vista pelo satélite.", "GOES, Sentinel-3, Landsat.", "Get land surface temperature, Surface UHI (LST-based), Plot LCZ vs. continuous variable"],
        ["ICU de dossel (UHI)", "Diferença entre a temperatura média do ar em estações urbanas e rurais.", "Estações + mapa LCZ.", "Air UHI intensity"],
        ["ICU de superfície (SUHI)", "Diferença de LST entre superfícies urbanas e rurais, ou entre classes LCZ.", "Pilha de LST + mapa LCZ.", "Surface UHI (LST-based)"],
    ],
) + """
<p>A ICU de dossel costuma ter pico algumas horas após o pôr do sol. A SUHI costuma ter pico perto do meio-dia solar e pode ser várias vezes maior, porque superfícies impermeáveis aquecem muito mais do que o ar acima delas. Uma série de SUHI não valida nem substitui uma série de ICU de estações; as duas respondem a processos físicos diferentes.</p>

<h3 id="parametros-lcz">Parâmetros LCZ e Parâmetros do Dossel Urbano</h3>
<p>O plugin oferece dois conjuntos de parâmetros com naturezas distintas. <strong>Get LCZ parameters</strong> consulta a tabela de Stewart e Oke para cada classe e devolve 34 valores fixos por classe. <strong>Get Urban Canopy Parameters</strong> baixa camadas observadas de forma urbana (GHSL, WUMPOD, vegetação e rugosidade direcional) e pode variar de pixel a pixel, mesmo dentro da mesma classe LCZ.</p>
<p>Use o primeiro quando precisar da tabela padrão para modelos, relatórios ou comparações entre cidades. Use o segundo quando quiser explicar diferenças dentro de uma classe ou alimentar modelos de interpolação por aprendizado de máquina.</p>
""" + table(
    ["Família", "Parâmetro", "Nomes na pilha", "Unidade", "Ideia física"],
    [[p[0], p[1], '<code>%s</code>' % p[2], p[3], p[4]] for p in manual_data.PARAM_FAMILIES],
) + """
<p>A pilha completa tem 35 bandas: o código de classe LCZ e os 34 parâmetros. Quando você escolhe um subconjunto em <strong>Parameters to keep</strong>, apenas as bandas escolhidas são gravadas.</p>

<h3>Saídas e relatórios</h3>
<p>As ferramentas gravam arquivos que o QGIS abre diretamente. Rasters saem como GeoTIFF, vetores como GeoPackage, tabelas como CSV e figuras como PNG. As ferramentas que produzem figura ou tabela também aceitam uma saída <strong>Report (HTML)</strong>: um relatório com as figuras incorporadas em base64 e as tabelas formatadas, limitadas às primeiras 50 linhas. O relatório pode ser aberto no navegador e impresso em PDF.</p>
<p>Os nomes das bandas são gravados no GeoTIFF quando o LCZ4py os fornece, como datas de LST, variáveis do ERA5 ou índices espectrais. Isso permite selecionar bandas por nome em outras ferramentas, como <strong>Statistics of a gridded stack per LCZ</strong>.</p>
"""

# --------------------------------------------------------------------------
# Interface e ajuda
# --------------------------------------------------------------------------
INTERFACE = """
<p>Os algoritmos do LCZ4QGIS são algoritmos de Processamento comuns. Isso significa que eles aparecem na caixa de ferramentas, aceitam entradas e saídas do QGIS, podem ser executados em lote e podem ser encadeados no Model Designer.</p>

<h3>Encontrar uma ferramenta</h3>
<p>Abra <em>Processing › Toolbox</em> e digite <code>LCZ</code> na caixa de busca, ou expanda o grupo <strong>LCZ4QGIS</strong>. Os nove subgrupos seguem a ordem do fluxo de trabalho, dos mapas às métricas de clima e seca. A busca também encontra pelo nome da função do LCZ4py, como <code>lcz_uhi_surface</code>.</p>

<h3>A janela de execução e o painel de ajuda</h3>
<p>Ao abrir uma ferramenta, a metade superior da janela contém os parâmetros. Parâmetros avançados ficam escondidos atrás do botão de opções avançadas e incluem filtros de tempo, estilo e resolução da figura, título, legenda, modelo de variograma e credenciais. O painel <strong>Help</strong>, à direita, traz a mesma documentação didática da seção de referência: resumo, quando usar, todos os parâmetros de entrada, os parâmetros gerados em cada saída, exemplo passo a passo, termos e links. O nome da ferramenta não é repetido no início do texto, porque o QGIS já o exibe no topo da janela.</p>
""" + fig("assets/help-panel.png", "Painel Help da ferramenta Surface UHI com resumo, quando usar e parâmetros de entrada.", "O painel <strong>Help</strong> da ferramenta <strong>Surface UHI (LST-based)</strong> em QGIS. O título aparece apenas na janela do algoritmo; o texto começa pelo resumo e lista os parâmetros de entrada, as saídas geradas, o exemplo, os termos e os links.", cls="help-fig", width=360) + """
<p>O log de execução, na parte inferior, informa o andamento, avisos e erros. Em execuções demoradas, o botão de cancelar interrompe o processo externo e os processos filhos. Se uma saída opcional não for gerada, o log mostra um aviso em vez de apagar as demais.</p>

<h3>Visualizador de figuras dentro do QGIS</h3>
<p>Sempre que uma ferramenta gera figura, o PNG é salvo no destino escolhido e também aparece no painel <strong>LCZ4QGIS figures</strong>, um dock à direita da janela do QGIS. Não é preciso sair do QGIS para conferir o resultado.</p>
<p>No topo do painel, a lista suspensa guarda as figuras geradas na sessão. Os botões <strong>Fit</strong>, <strong>−</strong>, <strong>+</strong> e <strong>1:1</strong> controlam o zoom; <strong>Ctrl + roda do mouse</strong> também amplia e reduz, e um clique duplo alterna entre ajustar à janela e tamanho real. <strong>Open file</strong> abre o PNG no visualizador de imagens do sistema e <strong>Open folder</strong> abre a pasta onde ele foi salvo. A linha de informações mostra as dimensões em pixels, a resolução em DPI e se um relatório HTML foi salvo.</p>
<p>Quando uma ferramenta gera várias figuras de uma vez (por exemplo, um mapa por parâmetro com sufixos <code>_2</code>, <code>_3</code> etc.), o visualizador exibe o primeiro arquivo; os demais ficam na mesma pasta e podem ser acessados por <strong>Open folder</strong>.</p>
<p>A caixa <strong>Open after run</strong> controla se o painel deve abrir sozinho nas próximas execuções. Para reabri-lo manualmente, use o ícone <strong>LCZ4QGIS figure viewer</strong> na barra de ferramentas ou o menu <em>Plugins › LCZ4QGIS</em>. Em execuções sem interface gráfica, como o <code>qgis_process</code>, o painel não é aberto; os arquivos continuam sendo gravados normalmente.</p>
""" + fig("assets/figure-viewer.png", "Painel LCZ4QGIS figures exibindo um mapa LCZ de Vaduz com controles de zoom, abertura de arquivo e pasta.", "O visualizador interno <strong>LCZ4QGIS figures</strong> exibe o PNG gerado pela ferramenta, com histórico da sessão, zoom, tamanho real e atalhos para abrir o arquivo ou a pasta. O PNG continua salvo no destino escolhido.", width=430) + """

<h3>Parâmetros comuns</h3>
<p>Alguns campos se repetem e mudam pouco entre ferramentas.</p>
""" + table(
    ["Campo", "O que significa"],
    [
        ["<strong>LCZ map</strong>", "GeoTIFF de classes LCZ (1 a 17; 0 = sem dado). Pode vir de qualquer ferramenta de aquisição do plugin."],
        ["<strong>Station observations</strong>", "Camada de pontos ou tabela com data, variável, identificador de estação e coordenadas."],
        ["<strong>Report (HTML)</strong>", "Relatório opcional para ferramentas com figura ou tabela; incorpora imagens e tabelas."],
        ["<strong>Figure style</strong>", "Preset de publicação: <code>default</code>, <code>nature</code>, <code>science</code> ou <code>generic_bw</code>. Define tamanho físico, tipografia e paleta da figura."],
        ["<strong>Print resolution (DPI)</strong>", "Resolução do PNG, disponível nos parâmetros avançados de toda ferramenta que gera figura. Padrão 300 DPI; intervalo de 72 a 1200 DPI. Use 600 DPI para traços finos, mapas detalhados ou impressão de alta qualidade."],
        ["<strong>Use colour-blind palette</strong>", "Troca a paleta LCZ por uma versão segura para deficiência de visão de cores."],
        ["<strong>Filter: years / months / start / end</strong>", "Filtros opcionais para restringir o período em ferramentas de estações. Anos e meses aceitam listas como <code>2020,2021</code> ou intervalos como <code>2015-2020</code>."],
    ],
) + note("dica", "Ajuda sempre à mão",
          "O painel Help pode ser aberto antes de preencher os parâmetros e permanece disponível durante a execução. Use os links de <strong>Sources &amp; tutorials</strong> para abrir o código-fonte da função no LCZ4py e os cadernos em inglês ou português no Colab.") + """
"""

# --------------------------------------------------------------------------
# Trilhas de aprendizagem
# --------------------------------------------------------------------------
TRACKS = []

TRACKS.append({
    "id": "trilha-mapa",
    "part": "Trilhas de aprendizagem",
    "nav": "1 · Mapa, área, parâmetros e UCP",
    "html": """
<span class="eyebrow">Trilha 1 · 30 a 45 min · 5 ferramentas</span>
<h2>Do mapa LCZ aos parâmetros da cidade</h2>
<p>Esta trilha parte de um nome de cidade e termina com a caracterização morfológica do município. Use Juiz de Fora ou Berlim nos exemplos; qualquer cidade coberta pelo produto global funciona. O objetivo é produzir um mapa, medir a composição de classes, extrair os 34 parâmetros LCZ e, opcionalmente, obter Parâmetros do Dossel Urbano observados.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li>Execute <strong>Get LCZ map (global)</strong> com <strong>City</strong> = <code>Juiz de Fora</code> e salve o raster como <code>jf_lcz.tif</code>.</li>
  <li>Execute <strong>Plot LCZ map</strong> com esse raster, <strong>Data type</strong> = <code>auto</code>, <strong>Title</strong> = <code>Juiz de Fora</code> e, nos parâmetros avançados, <strong>Figure style</strong> = <code>nature</code> e <strong>Print resolution (DPI)</strong> = <code>600</code> se a figura for para impressão. Salve a figura e, se quiser, preencha <strong>Report (HTML)</strong>.</li>
  <li>Execute <strong>Calculate area per LCZ class</strong> com <strong>Chart type</strong> = <code>bar</code>. Defina <strong>Table (CSV)</strong>, <strong>Figure (PNG)</strong> e <strong>Report (HTML)</strong>.</li>
  <li>Execute <strong>Get LCZ parameters</strong> deixando <strong>Parameters to keep</strong> vazio e conecte <code>jf_lcz.tif</code>. Salve a pilha como <code>jf_parametros.tif</code>. Se quiser uma tabela por classe para GIS, defina também <strong>Parameters (polygons)</strong>.</li>
  <li>Execute <strong>Plot LCZ morphological parameters</strong> conectando a pilha, selecionando <code>svf_mean</code>, <code>BSF_mean</code> e <code>AH_mean</code>, com <strong>Chart type</strong> = <code>map</code> e <strong>Facet panels into one figure</strong> marcado.</li>
  <li>Opcionalmente, execute <strong>Get Urban Canopy Parameters</strong> com a pilha completa. No primeiro teste, desmarque <strong>GHSL</strong> para reduzir o volume de download.</li>
</ol>
""" + fig("assets/vaduz-area.png", "Gráfico de barras das áreas por classe LCZ de Vaduz, com percentuais sobre as barras e cores oficiais.", "Saída de <strong>Calculate area per LCZ class</strong> para Vaduz. As barras estão ordenadas pela classe LCZ e os percentuais aparecem acima de cada barra.", width=620) + """
<h3>Como ler os resultados</h3>
<p>O mapa mostra onde cada classe aparece; o gráfico de barras mostra quanto cada uma pesa. Em Vaduz, por exemplo, a maior parte da área recortada é ocupada por vegetação arbórea densa (classe 11), seguida de rocha ou pavimento (15) e baixo-aberto (6). Esses números descrevem os pixels disponíveis no recorte, que inclui encostas e áreas naturais vizinhas, não apenas o centro urbano.</p>
<p>Na pilha de parâmetros, <code>svf_mean</code> tende a ser menor nas classes compactas (1, 2 e 3) e maior em áreas abertas e naturais. <code>BSF_mean</code>, <code>ISF_mean</code> e <code>AH_mean</code> seguem o sentido oposto: crescem onde a superfície é mais construída e impermeável. Se esses padrões não aparecerem, verifique se o raster LCZ de entrada é realmente um mapa de classes e se a seleção de parâmetros corresponde ao que você espera.</p>
<p>Os valores de <strong>Get LCZ parameters</strong> são constantes por classe. Já os UCP de <strong>Get Urban Canopy Parameters</strong> variam pixel a pixel e podem distinguir dois bairros ambos mapeados como LCZ 2. Por isso os UCP são úteis como preditores na trilha de interpolação por aprendizado de máquina.</p>
""" + note("dica", "Organize os arquivos",
          "Guarde o mapa LCZ, a pilha de parâmetros e as figuras na mesma pasta do projeto. Use nomes que indiquem cidade e conteúdo, como <code>jf_lcz.tif</code>, <code>jf_parametros.tif</code> e <code>jf_area_2024.png</code>. O cache do LCZ4py não substitui essa pasta."),
})

TRACKS.append({
    "id": "trilha-superficie",
    "part": "Trilhas de aprendizagem",
    "nav": "2 · LST e ilha de calor de superfície",
    "html": """
<span class="eyebrow">Trilha 2 · 40 a 60 min · 4 ferramentas</span>
<h2>Temperatura da superfície e SUHI</h2>
<p>Aqui a pergunta é: quanto a superfície urbana é mais quente do que o entorno, e quais classes LCZ concentram esse contraste? A trilha usa LST de satélite e o mapa LCZ na mesma grade. O exemplo de Berlim usa Sentinel-3 porque a cidade está fora da cobertura diária do GOES.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li>Execute <strong>Get LCZ map (global)</strong> para <code>Berlin</code> e salve <code>berlim_lcz.tif</code>.</li>
  <li>Execute <strong>Get land surface temperature (GOES / Sentinel-3 / Landsat)</strong> com <strong>Source</strong> = <code>sentinel3</code>, <strong>Start date</strong> = <code>2024-07-01</code>, <strong>End date</strong> = <code>2024-07-10</code> e <strong>Units</strong> = <code>C</code>. Salve a pilha como <code>berlim_lst_jul.tif</code>.</li>
  <li>Abra a pilha em <strong>Plot LCZ map</strong> com <strong>Data type</strong> = <code>continuous</code> para conferir a distribuição espacial e a legenda contínua.</li>
  <li>Execute <strong>Surface UHI (LST-based)</strong> com o mapa e a pilha, <strong>Method</strong> = <code>urban_rural</code> e salve tabela, figura e relatório.</li>
  <li>Repita para <code>lcz</code> com <strong>Reference LCZ (rural)</strong> = <code>14</code>, depois para <code>utfvi</code> e <code>hotspot</code>. Em cada execução, use um nome de saída diferente.</li>
</ol>
""" + table(
    ["Método", "Pergunta que responde", "Saída principal"],
    [
        ["<code>urban_rural</code>", "Qual é a diferença média de LST entre pixels urbanos (LCZ 1-10) e rurais (LCZ 11-16) em cada data?", "Série temporal e tabela."],
        ["<code>percentile</code>", "Qual é o contraste usando um percentil baixo da LST rural como linha de base?", "Série temporal e tabela."],
        ["<code>lcz</code>", "Qual classe LCZ é mais quente em relação a uma classe de referência, em média?", "Barras de ΔT por classe e tabela."],
        ["<code>utfvi</code>", "Onde, em uma data específica, o estresse térmico relativo é pior?", "Mapa de classes UTFVI e frequência das categorias."],
        ["<code>hotspot</code>", "Onde há agrupamentos estatisticamente significativos de calor ou frio?", "Mapa de hot spots e cold spots (Getis-Ord Gi*)."],
        ["<code>transect</code>", "Como a anomalia de LST varia com a distância do pixel urbano mais próximo?", "Perfil de gradiente urbano-rural."],
        ["<code>persistence</code>", "Em que fração das datas cada pixel ficou acima da referência rural do dia?", "Mapa de persistência e resumo por classe."],
    ],
) + """
<h3>Como ler os resultados</h3>
<p>Em <code>lcz</code>, cada barra é a LST média de uma classe menos a LST média da classe de referência, com intervalo de confiança entre as datas. Classes construídas compactas e impermeáveis costumam ficar do lado positivo; classes vegetadas e corpos d'água tendem a ficar perto de zero ou negativas. O resultado depende da estação do ano, do horário das imagens e da fração de pixels válidos em cada data.</p>
<p>Em <code>utfvi</code> e <code>hotspot</code>, a saída é espacial. O UTFVI normaliza cada cena pela própria média em Kelvin e agrupa os valores em seis categorias, de excelente a péssimo. O Gi* testa se um pixel e seus vizinhos formam um agrupamento significativo, o que é uma afirmação diferente de “este pixel tem LST alta”.</p>
<p>Antes de confiar em uma data, verifique quantos pixels urbanos e rurais entraram na média. Em imagens Sentinel-3 sem máscara de nuvem por pixel, nuvens frias podem contaminar o percentil rural e inflar artificialmente a SUHI. Prefira percentis a partir de 25 ou inspecione a distribuição da LST rural.</p>
""" + note("atencao", "SUHI não é ICU de dossel",
          "A SUHI compara superfícies; a ICU de dossel compara ar a 2 m. Os valores, o horário de pico e a interpretação são diferentes. Não trate uma como validação da outra. Para a ICU de estações, veja a <a href='#trilha-estacoes'>Trilha 5</a>.") + """
<p>Se a pilha de LST sair vazia ou com poucas bandas, amplie o intervalo de datas, reduza a cobertura de nuvem ou troque a fonte. O Sentinel-3 é global, mas tem resolução de cerca de 1 km; o Landsat oferece pixels menores, com revisita maior. O GOES só cobre as Américas.</p>
""",
})

TRACKS.append({
    "id": "trilha-indices",
    "part": "Trilhas de aprendizagem",
    "nav": "3 · Sentinel-2, índices e relações",
    "html": """
<span class="eyebrow">Trilha 3 · 30 a 45 min · 5 ferramentas</span>
<h2>Índices espectrais por classe LCZ</h2>
<p>Os índices espectrais ajudam a explicar por que duas classes LCZ se comportam de forma diferente: vegetação, área construída, água e solo exposto deixam marcas em bandas específicas do Sentinel-2 e do Landsat. O exemplo usa Juiz de Fora, com uma composição Sentinel-2 de 2024.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li>Obtenha o mapa LCZ de <code>Juiz de Fora</code> com <strong>Get LCZ map (global)</strong>.</li>
  <li>Execute <strong>Get Planetary Computer imagery</strong> com <strong>Collection</strong> = <code>sentinel-2-l2a</code>, <strong>Start date</strong> = <code>2024-06-01</code>, <strong>End date</strong> = <code>2024-08-31</code> e <strong>Max cloud cover (%)</strong> = <code>20</code>. Em <strong>Assets/bands</strong>, informe <code>B04, B03, B02, B08, B11</code> para incluir o infravermelho de ondas curtas.</li>
  <li>Execute <strong>Compute spectral indices</strong> conectando a pilha do Sentinel-2 e selecionando <code>NDVI</code>, <code>NDBI</code>, <code>NDWI</code> e, se quiser, <code>EVI</code> e <code>MNDWI</code>.</li>
  <li>Execute <strong>Statistics of spectral indices per LCZ</strong> com o mapa LCZ e a pilha de índices. Escolha <strong>Chart type</strong> = <code>box</code> e salve a tabela e a figura.</li>
  <li>Opcionalmente, execute <strong>Plot LCZ vs. continuous variable</strong> usando o mapa LCZ e um índice exportado como banda única, ou use <strong>Get canopy height</strong> e compare a altura do dossel entre classes.</li>
</ol>
""" + fig("assets/sentinel2-juiz-de-fora.png", "Composição em cor verdadeira Sentinel-2 L2A de Juiz de Fora, com área urbana clara no centro e vegetação em tons de verde e solo em tons de bege.", "Composição em cor verdadeira do Sentinel-2 L2A sobre Juiz de Fora, produzida no caderno 04 do LCZ4py. A mancha urbana clara no centro contrasta com a vegetação e o solo ao redor.", width=460) + """
<h3>Como ler os resultados</h3>
<p>O NDVI mede vigor e densidade da vegetação. Espere valores maiores em vegetação arbórea densa (11), vegetação arbórea esparsa (12) e vegetação herbácea (14), e menores em classes construídas e impermeáveis. O NDBI realça superfícies construídas; o NDWI e o MNDWI realçam corpos d'água. Os valores exatos variam com a cena, a correção atmosférica e a fenologia.</p>
<p>Os gráficos de caixa mostram a distribuição completa dos pixels de cada classe, incluindo valores extremos. Os gráficos de barras mostram a média com intervalo de confiança de 95%. Uma diferença entre classes é mais convincente quando as distribuições se separam e quando o padrão se repete em datas diferentes, não em uma única cena.</p>
""" + note("dica", "Escolha as bandas antes do índice",
          "O Sentinel-2 padrão do atalho <code>sentinel-2-l2a</code> traz <code>B04</code>, <code>B03</code>, <code>B02</code> e <code>B08</code>. Sem <code>B11</code>, índices como NDBI e MNDWI não podem ser calculados. Se a ferramenta informar que faltam bandas, volte ao passo 2 e inclua o ativo necessário.") + """
<p>Se o NDVI de áreas urbanas parecer alto demais, verifique a data da cena, a cobertura de nuvens e se a máscara de água/vegetação do produto foi aplicada. Compare também os resultados com a paleta LCZ: um pixel classificado como LCZ 6 (baixo-aberto) pode ter jardins e árvores suficientes para elevar o NDVI médio.</p>
""",
})

TRACKS.append({
    "id": "trilha-clima",
    "part": "Trilhas de aprendizagem",
    "nav": "4 · Clima e ambiente em grade",
    "html": """
<span class="eyebrow">Trilha 4 · 40 a 60 min · 6 ferramentas</span>
<h2>Chuva, clima, seca e poluição na grade LCZ</h2>
<p>As ferramentas de grade baixam dados globais ou regionais e os reamostram para a mesma grade do mapa LCZ. O resultado é uma pilha de bandas temporais que pode ser resumida por classe com estatísticas zonais ou comparada em gráficos de distribuição.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li>Obtenha o mapa LCZ de uma cidade. Para testar o ERA5-Land diário, escolha uma cidade da América Latina, como <code>Montevideo</code>. Para o ERA5-Land global, qualquer cidade serve, mas é preciso configurar a autenticação do CDS.</li>
  <li>Execute <strong>CHIRPS rainfall on the LCZ grid</strong> com <strong>Resolution</strong> = <code>monthly</code>, <strong>Years</strong> = <code>2023</code> e <strong>Months</strong> = <code>1,2</code>. Salve a pilha.</li>
  <li>Execute <strong>Statistics of a gridded stack per LCZ</strong> com o mapa LCZ e a pilha do CHIRPS, <strong>Band</strong> vazio (todos os meses), <strong>Variable label</strong> = <code>Rainfall</code> e <strong>Units</strong> = <code>mm</code>.</li>
  <li>Para o clima diário, execute <strong>ERA5-Land daily on the LCZ grid (Latin America)</strong> com <strong>Years</strong> = <code>2023</code>, <strong>Months</strong> = <code>1,2</code> e <strong>Variables</strong> = <code>t2m, tp</code>.</li>
  <li>Para qualquer região, use <strong>ERA5-Land monthly on the LCZ grid (global, CDS API)</strong> com a configuração de autenticação do CDS.</li>
  <li>Baixe <strong>PDSI</strong> do TerraClimate e camadas de poluição do <strong>GHAP</strong> ou do <strong>MERRA-2</strong> conforme a necessidade. Resuma cada pilha com <strong>Statistics of a gridded stack per LCZ</strong>.</li>
</ol>
""" + table(
    ["Conjunto", "Ferramenta", "Cobertura", "Credencial", "Resolução temporal"],
    [
        ["CHIRPS", "CHIRPS rainfall on the LCZ grid", "Quase global", "Nenhuma", "Diária, mensal ou anual"],
        ["ERA5-Land diário", "ERA5-Land daily on the LCZ grid (Latin America)", "América Latina", "Nenhuma", "Diária (uma banda por dia)"],
        ["ERA5-Land mensal", "ERA5-Land monthly on the LCZ grid (global, CDS API)", "Global", "Chave CDS", "Mensal"],
        ["TerraClimate PDSI", "Drought index (PDSI) on the LCZ grid", "Global", "Nenhuma", "Mensal"],
        ["GHAP", "Air pollution (GHAP) on the LCZ grid", "Global", "Nenhuma", "Mensal, diária ou anual (O3 e CO anuais)"],
        ["MERRA-2", "Air pollution (MERRA-2) on the LCZ grid", "Global", "Earthdata", "Mensal ou diária (SO2 mensal)"],
    ],
) + """
<h3>Como ler os resultados</h3>
<p>As pilhas de chuva e clima são séries por pixel. Ao resumir por classe com <strong>Statistics of a gridded stack per LCZ</strong>, cada linha representa uma classe LCZ presente no mapa, com contagem de pixels, média, desvio padrão, mínimo, máximo e mediana. Esse resumo é útil para ver, por exemplo, se áreas mais impermeáveis têm médias de temperatura maiores ou se a poluição se concentra em classes industriais e compactas.</p>
<p>Evite misturar variáveis ou datas na mesma estatística: use <strong>Band</strong> para escolher uma banda específica quando quiser comparar um mês, uma variável ou um poluente. Para distribuições por pixel, exporte uma banda como GeoTIFF de banda única e use <strong>Plot LCZ vs. continuous variable</strong>.</p>
""" + note("atencao", "Unidades e cobertura",
          "O ERA5-Land diário cobre apenas a América Latina; fora dessa janela, use a versão global mensal. O PDSI é adimensional e negativo indica seca. O PM2.5 do GHAP e do MERRA-2 vem em µg/m³, enquanto o AOD é adimensional. Confira os nomes das bandas no GeoTIFF antes de interpretar um valor.") + """
<p>A primeira execução de cada conjunto costuma demorar mais. Os arquivos brutos ficam em cache e as execuções seguintes com os mesmos anos, meses e área tendem a ser rápidas. Se o CDS ou o Earthdata retornarem erro de autenticação, revise a configuração de autenticação e o campo de senha.</p>
""",
})

TRACKS.append({
    "id": "trilha-estacoes",
    "part": "Trilhas de aprendizagem",
    "nav": "5 · Estações, anomalias e ICU",
    "html": """
<span class="eyebrow">Trilha 5 · 45 a 60 min · 5 ferramentas</span>
<h2>Séries temporais, anomalias e ilha de calor de dossel</h2>
<p>Esta trilha usa o conjunto de Berlim (23 estações, temperatura do ar horária entre 2019 e 2020) e o mapa LCZ da cidade. O fio condutor é comparar as estações pela classe LCZ do pixel onde estão inseridas, em vez de usar distância ao centro ou limites administrativos.</p>

<h3>Preparar os dados</h3>
<p>Baixe o arquivo <a href="https://github.com/ByMaxAnjos/LCZ4py/blob/main/lcz_data_berlin.csv">lcz_data_berlin.csv</a> e carregue-o no QGIS como camada de tabela. Se preferir uma camada de pontos, crie uma camada a partir de <code>Longitude</code> e <code>Latitude</code> (EPSG:4326) e salve-a como GeoPackage. Nos algoritmos, associe:</p>
""" + table(
    ["Campo do algoritmo", "Coluna do arquivo"],
    [
        ["<strong>Date/time field</strong>", "<code>date</code>"],
        ["<strong>Variable field</strong>", "<code>airT</code>"],
        ["<strong>Station id field</strong>", "<code>station</code>"],
        ["<strong>Latitude field (if not point geometry)</strong> / <strong>Longitude field</strong>", "<code>Latitude</code> / <code>Longitude</code> (se a entrada não tiver geometria de ponto)"],
    ],
) + """
<h3>Passo a passo</h3>
<ol class="steps">
  <li><strong>Série por LCZ.</strong> Execute <strong>LCZ time series</strong> com o mapa LCZ e a tabela de Berlim. Use <strong>Time frequency</strong> = <code>day</code>, <strong>Chart type</strong> = <code>basic_line</code> e, se quiser, <strong>Split by</strong> = <code>month</code>. Salve figura e tabela.</li>
  <li><strong>Anomalias por estação.</strong> Execute <strong>Temperature anomalies per LCZ</strong> com <strong>Chart type</strong> = <code>diverging_bar</code>. Cada estação é comparada à média da rede no período; a tabela traz valor médio, referência, anomalia e contagem.</li>
  <li><strong>Mapa de anomalias.</strong> Execute <strong>Anomaly map (interpolated)</strong> com <strong>Spatial resolution (m)</strong> = <code>100</code>, <strong>Method</strong> = <code>krige</code>, <strong>Temporal resolution</strong> = <code>day</code> e <strong>Use LCZ as drift</strong> marcado. O raster terá uma banda por dia.</li>
  <li><strong>ICU de dossel.</strong> Execute <strong>Air UHI intensity</strong> com <strong>Time frequency</strong> = <code>day</code>, <strong>Urban/rural definition</strong> = <code>LCZ</code> e <strong>Group urban/rural in one panel</strong> marcado. Salve figura e tabela.</li>
  <li><strong>Conferir o mapa de anomalias.</strong> Abra o raster em <strong>Plot interpolated map</strong> com <strong>Palette</strong> = <code>muted</code> e <strong>Units</strong> = <code>°C</code>.</li>
</ol>
""" + fig("assets/berlin-uhi.png", "Série temporal de temperatura urbana e rural e intensidade da UHI para Berlim entre 2019 e 2020.", "Saída de <strong>Air UHI intensity</strong> para Berlim com dados de 2019 e 2020 e agrupamento urbano/rural no mesmo painel. Use como exemplo de formato; a leitura dos valores exige conferir a rede, o período e a classe LCZ de cada estação.", width=640) + """
<h3>Como ler os resultados</h3>
<p>Na série por LCZ, cada curva é a média das estações daquela classe em cada passo temporal. Picos e vales acompanham o tempo sinótico: dias de sol e pouco vento favorecem contrastes noturnos maiores, enquanto frentes frias e ventos fortes misturam a camada urbana e reduzem a diferença entre classes.</p>
<p>Na ICU, a intensidade é a média urbana menos a média rural, em °C. Com a definição por LCZ, as classes 1 a 10 formam o grupo urbano e as classes 11 a 16 o grupo rural; a classe 17 (corpos d'água) fica fora. Passos em que um dos grupos não tem observação válida são descartados, então a série pode ter menos pontos do que a original. Anomalias e ICU respondem a perguntas diferentes: a anomalia compara cada estação à média da rede; a ICU compara dois grupos definidos.</p>
<p>No mapa de anomalias, cada banda é uma superfície interpolada das anomalias das estações naquele passo temporal. A krigagem com deriva usa o padrão LCZ como tendência de larga escala. Áreas com poucas estações próximas têm maior incerteza, mesmo que o método produza uma superfície contínua.</p>
""" + note("dica", "Teste a definição urbano/rural",
          "Se a rede não tiver estações em classes rurais adequadas, a ICU por LCZ pode falhar ou ficar instável. Use <strong>Urban/rural definition</strong> = <code>manual</code> e informe listas de IDs em <strong>Urban station ids (manual)</strong> e <strong>Rural station ids (manual)</strong>. Documente a escolha no relatório.") + """
""",
})

TRACKS.append({
    "id": "trilha-conforto",
    "part": "Trilhas de aprendizagem",
    "nav": "6 · DTR, graus-hora, UTCI e calor",
    "html": """
<span class="eyebrow">Trilha 6 · 35 a 50 min · 4 ferramentas</span>
<h2>Conforto térmico e calor antropogênico</h2>
<p>As ferramentas desta trilha ligam a morfologia LCZ a métricas de exposição humana e balanço de energia. DTR e graus-hora usam séries de estações; UTCI e calor antropogênico usam rasters ou valores constantes e um mapa LCZ.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li><strong>DTR.</strong> Execute <strong>Diurnal temperature range</strong> com o mapa LCZ e as estações de Berlim, <strong>Temporal resolution</strong> = <code>day</code>. Se a série tiver menos de 24 observações por dia, a máxima e a mínima diárias podem não representar o ciclo completo.</li>
  <li><strong>Graus-hora.</strong> Execute <strong>Degree hours (heating / cooling)</strong> com <strong>Base temperature (C)</strong> = <code>18</code> e <strong>Type</strong> = <code>cooling</code>. Repita com <code>heating</code> para o período frio e compare.</li>
  <li><strong>Calor antropogênico.</strong> Execute <strong>Anthropogenic heat flux</strong> com o mapa LCZ e <strong>Method</strong> = <code>simple</code>. Salve o raster e a figura. Repita com <code>detailed</code> para comparar.</li>
  <li><strong>UTCI.</strong> Para um cenário ilustrativo de tarde de onda de calor, use os seguintes valores constantes: <strong>Air temperature (C)</strong> = <code>34</code>, <strong>Wind speed (m/s)</strong> = <code>2.0</code>, <strong>Relative humidity (%)</strong> = <code>45</code>. Deixe <strong>Mean radiant temperature</strong> vazio e conecte o mapa LCZ em <strong>LCZ map (optional)</strong>. Escolha <strong>Output</strong> = <code>category</code> e salve a figura.</li>
</ol>
""" + note("nota", "Dados insuficientes para UTCI real",
          "O arquivo de Berlim usado nas outras trilhas contém apenas temperatura do ar. Para um UTCI com dados observados, é preciso ter também vento, umidade relativa e, idealmente, temperatura média radiante (Tmrt). O exemplo com valores constantes serve para mostrar o efeito da classe LCZ sobre o estresse térmico quando o tempo é mantido igual em todos os pontos.") + """
<h3>Como ler os resultados</h3>
<p>A DTR é calculada por estação e por dia como máxima menos mínima. Dias com poucas observações podem subestimar a amplitude. O gráfico de caixas compara a distribuição entre classes LCZ e distingue classes construídas de naturais.</p>
<p>Os graus-hora acumulam o excesso (refrigeração) ou a falta (aquecimento) de temperatura em relação à base. A função assume observações horárias: com dados a cada três horas, cada linha conta como um passo, não como uma hora de relógio. Verifique a coluna de contagem de observações antes de comparar estações com frequências diferentes.</p>
<p>No UTCI, valores são temperaturas equivalentes em °C. Com <strong>Output</strong> = <code>category</code>, cada pixel ou valor recebe uma classe de estresse, de frio extremo a calor extremo. Com o mapa LCZ e sem Tmrt medida, o LCZ4py estima a temperatura radiante a partir do fator de visão do céu da classe, de modo que classes compactas tendem a apresentar estresse maior do que classes abertas sob a mesma condição meteorológica. A implementação é uma aproximação de triagem; não substitui o cálculo operacional completo do UTCI.</p>
<p>O calor antropogênico <code>simple</code> usa valores de literatura por classe; o <code>detailed</code> combina frações de superfície e altura dos elementos de rugosidade. Os dois são estimativas baseadas em classe, não medições de consumo de energia.</p>
""" + note("atencao", "Interprete com cautela",
          "DTR, graus-hora, UTCI e QF respondem a perguntas diferentes. Não some graus-hora de refrigeração e aquecimento para obter um “índice de conforto” nem compare UTCI de cidades diferentes sem controlar a condição meteorológica. Use as métricas como indicadores complementares, com as limitações descritas no capítulo de boas práticas.") + """
""",
})

TRACKS.append({
    "id": "trilha-interpolacao",
    "part": "Trilhas de aprendizagem",
    "nav": "7 · Interpolação espacial",
    "html": """
<span class="eyebrow">Trilha 7 · 50 a 70 min · 6 ferramentas</span>
<h2>Interpolação espacial e validação</h2>
<p>Interpolar estações produz uma superfície contínua, mas a superfície só é confiável se o método for adequado à densidade de estações e se houver validação. Esta trilha compara a interpolação geoestatística clássica (krigagem, RBF e IDW) com a abordagem de aprendizado de máquina que usa Parâmetros do Dossel Urbano.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li><strong>Variograma.</strong> Execute <strong>Variogram</strong> com o mapa LCZ e as estações de Berlim, <strong>Model</strong> = <code>Sph</code> e <strong>Lags</strong> = <code>20</code>. Salve tabela e figura.</li>
  <li><strong>Mapa interpolado.</strong> Execute <strong>Interpolate air temperature (kriging / RBF / IDW)</strong> com <strong>Spatial resolution (m)</strong> = <code>100</code>, <strong>Temporal resolution</strong> = <code>day</code>, <strong>Method</strong> = <code>krige</code>, <strong>Variogram model</strong> = <code>Sph</code> e <strong>Use LCZ as drift</strong> marcado.</li>
  <li><strong>Figura.</strong> Execute <strong>Plot interpolated map</strong> com o raster, <strong>Palette</strong> = <code>muted</code>, <strong>Units</strong> = <code>°C</code> e <strong>Facet bands</strong> ligado se a pilha tiver muitos dias.</li>
  <li><strong>Validação clássica.</strong> Execute <strong>Evaluate interpolation (LOOCV / hold-out)</strong> com os mesmos dados, <strong>Leave-one-out cross-validation</strong> marcado e <strong>Use LCZ as drift</strong> marcado. Salve o CSV.</li>
  <li><strong>Interpolação por ML.</strong> Execute <strong>Interpolate with machine learning + UCP</strong> com <strong>Model</strong> = <code>rf</code>, <strong>Trees (rf)</strong> = <code>200</code>, <strong>Spatial resolution (m)</strong> = <code>100</code> e <strong>Temporal resolution</strong> = <code>day</code>. Defina também <strong>Uncertainty raster</strong> e <strong>Feature importance (CSV)</strong>.</li>
  <li><strong>Validação da ML.</strong> Execute <strong>Evaluate ML interpolation</strong> com os mesmos parâmetros e compare RMSE, MAE e R² com a validação da krigagem.</li>
</ol>
""" + table(
    ["Método", "Como funciona", "Quando costuma fazer sentido", "Limitação"],
    [
        ["<code>krige</code>", "Pondera estações pela correlação espacial estimada no variograma; com <strong>Use LCZ as drift</strong>, usa a classe LCZ como tendência.", "Redes com dezenas de estações e correlação espacial clara.", "Depende do variograma e da densidade de estações; pode ser lenta em séries longas."],
        ["<code>rbf</code>", "Ajusta uma superfície suave por função de base radial.", "Redes médias (cerca de 10 a 200 estações) e campos suaves.", "Não usa LCZ; pode oscilar em grandes vazios de estações."],
        ["<code>idw</code>", "Pondera pelo inverso da distância.", "Exploração rápida e comparação de base.", "Não modela correlação espacial nem barreiras urbanas."],
        ["<code>rf</code> / <code>ols</code> + UCP", "Treina um modelo usando UCP observados como preditores e prevê em cada pixel.", "Redes esparsas em que a forma urbana explica parte da variação.", "Depende da qualidade dos UCP e da representatividade das estações; exige validação."],
    ],
) + """
<h3>Como ler os resultados</h3>
<p>O variograma mostra até que distância as estações ainda são parecidas. Se o alcance for curto em relação ao espaçamento da rede, a interpolação terá pouca informação entre estações. A validação cruzada estima o erro típico: RMSE e MAE estão nas unidades da variável (por exemplo, °C) e R² indica a fração da variância explicada nas previsões fora da amostra. Um R² alto em um modelo com muitas variáveis pode esconder sobreajuste; por isso a validação é obrigatória.</p>
<p>Na interpolação por ML, o raster de incerteza mostra a dispersão das árvores do Random Forest. Valores altos indicam pixels em que as árvores discordam mais, muitas vezes em áreas sem estações parecidas. O CSV de importância lista os preditores que mais reduziram o erro. Se GHSL, WUMPOD ou vegetação dominarem, isso ajuda a explicar por que o modelo prevê temperaturas diferentes dentro da mesma classe LCZ.</p>
""" + note("dica", "Ordem de trabalho",
          "Comece pelo variograma e pela krigagem com validação. Só depois teste ML + UCP, usando o mesmo período e a mesma divisão de validação. Compare RMSE e MAE, mas também inspecione mapas de resíduos e a incerteza. Um modelo mais complexo que não melhora a validação não deve ser adotado só pela aparência do mapa.") + """
""",
})

TRACKS.append({
    "id": "trilha-seca",
    "part": "Trilhas de aprendizagem",
    "nav": "8 · Seca: CHIRPS, SPI e SPEI",
    "html": """
<span class="eyebrow">Trilha 8 · 30 a 45 min · 3 ferramentas</span>
<h2>Chuva, SPI e SPEI em múltiplas escalas</h2>
<p>Os índices SPI e SPEI transformam uma série mensal de chuva (e, no caso do SPEI, também a demanda evaporativa) em valores padronizados comparáveis entre lugares e épocas. As escalas de 1, 3, 6 e 12 meses respondem a secas de curta e longa duração.</p>

<h3>Passo a passo</h3>
<ol class="steps">
  <li><strong>Contexto em grade.</strong> Execute <strong>CHIRPS rainfall on the LCZ grid</strong> com <strong>Resolution</strong> = <code>monthly</code> e <strong>Years</strong> = <code>2019-2023</code>. Use <strong>Statistics of a gridded stack per LCZ</strong> para ver a chuva por classe LCZ.</li>
  <li><strong>Monte a tabela mensal.</strong> O SPI e o SPEI recebem uma tabela com data, chuva e, se houver vários locais, um código de local. Exemplo:</li>
</ol>
""" + code("Exemplo de tabela mensal (CSV)", """date,code_muni,rainfall_mm,tmean_c,pet_mm
2020-01-01,Vaduz,52.4,1.2,18.0
2020-02-01,Vaduz,48.1,2.5,25.4
2020-03-01,Vaduz,61.7,6.8,52.0""") + """
<ol class="steps" start="3">
  <li><strong>SPI.</strong> Execute <strong>SPI (Standardised Precipitation Index)</strong> conectando a tabela em <strong>Monthly observations table</strong>. Escolha <strong>Date field</strong> = <code>date</code>, <strong>Rainfall field (mm)</strong> = <code>rainfall_mm</code> e <strong>Group/location field (optional)</strong> = <code>code_muni</code>. Mantenha <strong>Scales</strong> = <code>1,3,6,12</code>. Se a série cobrir pelo menos 30 anos, informe <strong>Reference start</strong> e <strong>Reference end</strong>; caso contrário, deixe vazio para usar todo o período.</li>
  <li><strong>SPEI.</strong> Execute <strong>SPEI</strong> com os mesmos campos de data, chuva e grupo. Em <strong>PET method</strong>, escolha <code>thornthwaite</code> e informe <strong>Temperature field (C)</strong> = <code>tmean_c</code>; ou escolha <code>column</code> e informe <strong>PET field (mm)</strong> = <code>pet_mm</code>. Salve a tabela.</li>
  <li><strong>Leitura.</strong> Abra os CSV no QGIS ou em uma planilha e compare as colunas <code>spi_1mo</code>, <code>spi_12mo</code>, <code>spei_1mo</code> e <code>spei_12mo</code> ao longo do tempo.</li>
</ol>
""" + table(
    ["Valor do índice", "Interpretação usual", "Observação"],
    [
        ["≥ +2,0", "Extremamente úmido", "SPI e SPEI."],
        ["+1,5 a +1,99", "Muito úmido", "SPI e SPEI."],
        ["+1,0 a +1,49", "Moderadamente úmido", "SPI e SPEI."],
        ["-0,99 a +0,99", "Próximo do normal", "SPI e SPEI."],
        ["-1,0 a -1,49", "Moderadamente seco (D1)", "SPI e SPEI."],
        ["-1,5 a -1,99", "Severamente seco (D2)", "SPI e SPEI."],
        ["≤ -2,0", "Extremamente seco (D3-D4)", "SPI e SPEI."],
    ],
) + """
<h3>Como ler os resultados</h3>
<p>O SPI usa apenas chuva. O SPEI desconta a evapotranspiração potencial, então responde também à temperatura e à demanda hídrica; em regiões que estão aquecendo, o SPEI pode indicar seca mesmo quando a chuva fica perto do normal. As escalas maiores suavizam a variabilidade mensal e destacam secas prolongadas.</p>
<p>Os valores são padronizados em relação ao período de referência. Comparar um SPI de 2023 calculado com a referência de 1991 a 2020 com outro calculado com 1981 a 2010 não é válido, porque as médias e desvios são diferentes. Se a série for curta, os índices ainda podem ser calculados, mas a incerteza do ajuste é maior e o período de referência deve ser informado no relatório.</p>
""" + note("atencao", "De onde vem a tabela mensal",
          "O plugin não converte diretamente a pilha raster do CHIRPS em uma tabela mensal por local. Você pode montar a tabela a partir de uma série de estação, de uma planilha ou de estatísticas zonais exportadas para os pontos de interesse. O importante é que cada linha tenha data mensal, chuva em mm e um código de local consistente.") + """
""",
})

# --------------------------------------------------------------------------
# Uso avançado
# --------------------------------------------------------------------------
RECEITAS = """
<p>Os algoritmos do LCZ4QGIS são cidadãos completos do Processamento do QGIS. Este capítulo mostra como executá-los em lote, encadear ferramentas no Model Designer, chamar pela linha de comando ou pelo console Python e aproveitar os relatórios HTML.</p>

<h3>Execução em lote</h3>
<p>O modo de lote serve quando a mesma ferramenta precisa rodar para várias cidades, arquivos ou parâmetros. O exemplo abaixo baixa o mapa global de três cidades.</p>
<ol class="steps">
  <li>Abra <strong>Get LCZ map (global)</strong> e clique em <em>Run as Batch Process…</em> no canto inferior da janela.</li>
  <li>Na tabela de lote, adicione três linhas. Na coluna <strong>City</strong>, preencha <code>Berlin</code>, <code>Lisboa</code> e <code>Montevideo</code>.</li>
  <li>Na coluna <strong>LCZ map</strong>, escolha <em>Save to File</em> e defina um destino para cada linha. O QGIS preenche automaticamente nomes numerados quando você usa <em>Fill down</em>.</li>
  <li>Clique em <strong>Run</strong>. O progresso aparece no gerenciador de tarefas; cada linha gera um arquivo independente.</li>
</ol>
<p>Para lotes maiores, prefira a linha de comando ou o console Python, que lidam melhor com dezenas de entradas e permitem registrar os erros em um arquivo.</p>

<h3>Model Designer</h3>
<p>No <em>Processing › Graphical Modeler</em> você encadeia algoritmos do LCZ4QGIS com ferramentas nativas. Um modelo útil para relatórios de cidade tem esta sequência:</p>
""" + code("Fluxo de um modelo no Model Designer", """Entrada: City (texto) e Pasta de saída (pasta)
  1. Get LCZ map (global)            -> LCZ map
  2. Plot LCZ map                    -> Figure (PNG) + Report (HTML)
  3. Calculate area per LCZ class    -> Table (CSV) + Figure (PNG) + Report (HTML)
  4. Get LCZ parameters              -> Parameters stack
  5. Plot LCZ morphological parameters -> Figure (PNG)""") + """
<p>No Model Designer, adicione uma <em>Entrada de texto</em> para <strong>City</strong> e uma <em>Entrada de pasta</em> para a saída. Arraste cada algoritmo da caixa de ferramentas para a área do modelo e conecte as saídas às entradas correspondentes. Use a expressão <code>@pasta_saida || '/berlim_lcz.tif'</code> para montar caminhos de saída, ou deixe o usuário escolher cada destino. Salve o modelo como <code>.model3</code> e execute-o como qualquer algoritmo.</p>

<h3>Linha de comando com qgis_process</h3>
<p>O <code>qgis_process</code> executa algoritmos sem abrir a interface. No macOS, ele fica em <code>/Applications/QGIS.app/Contents/MacOS/bin/qgis_process</code>; no Linux, costuma estar no PATH; no Windows, na pasta de instalação do QGIS.</p>
""" + code("Listar e consultar algoritmos", """qgis_process list | grep lcz4qgis
qgis_process help lcz4qgis:lcz_get_map
qgis_process help lcz4qgis:lcz_uhi_surface""") + code("Executar o mapa global de Berlim", """qgis_process run lcz4qgis:lcz_get_map -- \\
  CITY=Berlin \\
  OUTPUT=/caminho/berlim_lcz.tif""") + """
<p>Os parâmetros vêm depois de <code>--</code>, no formato <code>NOME=valor</code>. Para listas, repita o parâmetro ou use o formato aceito pelo algoritmo. A opção <code>--json</code> imprime o resultado em JSON, útil em scripts. Para executar em segundo plano, redirecione a saída para um log e verifique o código de retorno.</p>
""" + note("dica", "Descubra os nomes dos parâmetros",
          "Use <code>qgis_process help lcz4qgis:nome_do_algoritmo</code> para ver a lista exata de parâmetros e saídas. Os nomes são os mesmos que aparecem no arquivo <code>specs.py</code> do plugin, como <code>CITY</code>, <code>LCZ_MAP</code>, <code>OUTPUT</code>, <code>FIGURE</code> e <code>REPORT</code>.") + """

<h3>Console Python do QGIS</h3>
<p>No console Python (<em>Plugins › Python Console</em>), o módulo <code>processing</code> executa qualquer algoritmo do plugin. O exemplo abaixo baixa o mapa de Berlim, calcula as áreas e gera um relatório:</p>
""" + code("Console Python do QGIS", """import processing

mapa = "/caminho/projeto/berlim_lcz.tif"
processing.run("lcz4qgis:lcz_get_map", {
    "CITY": "Berlin",
    "OUTPUT": mapa,
})

areas = processing.run("lcz4qgis:lcz_cal_area", {
    "LCZ_MAP": mapa,
    "PLOT_TYPE": "bar",
    "INCLUSIVE": False,
    "TABLE": "/caminho/projeto/berlim_areas.csv",
    "FIGURE": "/caminho/projeto/berlim_areas.png",
    "REPORT": "/caminho/projeto/berlim_areas.html",
})
print(areas["TABLE"])""") + """
<p>Para processar várias cidades, coloque a chamada dentro de um laço e trate exceções com <code>try/except</code>. Cada execução devolve um dicionário com os caminhos das saídas. Evite rodar lotes muito grandes na interface do QGIS; para séries longas, use a linha de comando em um terminal ou script.</p>

<h3>Relatórios HTML</h3>
<p>As ferramentas que geram figura ou tabela aceitam o parâmetro opcional <strong>Report (HTML)</strong>. O relatório usa a mesma identidade visual do plugin, com as 17 cores LCZ no topo, figuras incorporadas em base64 e tabelas formatadas. Como as imagens ficam embutidas, o arquivo HTML pode ser enviado por e-mail ou aberto em qualquer navegador sem depender da pasta de origem.</p>
<p>As tabelas do relatório mostram as primeiras 50 linhas do CSV, com um aviso quando há mais linhas. Para o conjunto completo, use o CSV. Para transformar o relatório em PDF, abra-o no navegador e use <em>Imprimir › Salvar como PDF</em>; o CSS de impressão remove sombras e evita cortar figuras e tabelas no meio.</p>
"""

SOLUCAO = """
<p>Os problemas mais frequentes têm causas simples: ambiente não configurado, área fora da cobertura de um produto regional, grade incompatível, credencial ausente ou poucos dados válidos. A tabela abaixo relaciona a mensagem ou o sintoma à verificação recomendada.</p>

<h3>Instalação e ambiente</h3>
""" + table(
    ["Sintoma", "Causa provável", "O que fazer"],
    [
        ["Mensagem “LCZ4py environment not configured”", "Nenhum Python com LCZ4py foi configurado.", "Abra <em>Settings › Options › LCZ4QGIS</em>, instale o ambiente gerenciado ou aponte um Python existente e clique em <strong>Check environment</strong>."],
        ["Barra de status: “Not ready — no Python configured”", "Ambiente gerenciado ainda não instalado ou caminho do Python vazio.", "Clique em <strong>Install / update LCZ4py</strong> no modo gerenciado, ou selecione <strong>Existing Python</strong> e informe o interpretador."],
        ["Aviso de que o uv não foi encontrado", "O executável <code>uv</code> não está no PATH.", "Instale o uv e reabra as opções, ou use um Python existente com o LCZ4py."],
        ["Instalação falha", "Pacote de origem inválido, falta de rede, proxy ou versão incompatível.", "Leia <em>Log Messages › LCZ4QGIS</em>. Confira o <strong>Package source</strong> (<code>LCZ4py&gt;=0.2</code>, URL Git ou pasta local) e tente novamente."],
        ["“LCZ4py is not usable with …”", "O interpretador escolhido não consegue importar o LCZ4py.", "Ative o ambiente correto no terminal e teste <code>python -c \"import LCZ4py; print(LCZ4py.__version__)\"</code>. Aponte para esse mesmo interpretador no plugin."],
        ["Plugin não aparece na caixa de ferramentas", "Plugin desabilitado ou pasta de plugins errada.", "Confirme em <em>Manage and Install Plugins</em> que LCZ4QGIS está marcado. Em desenvolvimento, verifique a ligação simbólica para a pasta <code>lcz4qgis</code>."],
    ],
) + """
<h3>Mapas e cobertura</h3>
""" + table(
    ["Sintoma", "Causa provável", "O que fazer"],
    [
        ["Cidade não encontrada ou mapa vazio", "Nome ambíguo, erro de grafia ou falha de rede no geocodificador.", "Use nome e país (<code>Berlin, Germany</code>) ou forneça um polígono. Verifique a conexão e tente novamente."],
        ["“Fora da cobertura europeia” ou “fora do CONUS”", "A área não pertence ao produto regional.", "Use <strong>Get LCZ map (global)</strong>."],
        ["Mapa da América Latina falha no ERA5-Land diário", "Fora da janela de cobertura do espelho (aprox. 119°W a 34°W, 57°S a 34°N).", "Use <strong>ERA5-Land monthly on the LCZ grid (global, CDS API)</strong>."],
        ["ID do LCZ Generator não baixa", "ID incorreto ou factsheet ainda não publicada.", "Copie o ID completo do endereço da factsheet. Confirme se o mapa está público no LCZ Generator."],
        ["Altura de dossel com arquivo enorme", "Resolução muito fina (próxima de 1,2 m) em área grande.", "Aumente <strong>Resolution (m)</strong>, por exemplo para 10 ou 20."],
    ],
) + """
<h3 id="problemas-dados">Dados, grades e credenciais</h3>
""" + table(
    ["Sintoma", "Causa provável", "O que fazer"],
    [
        ["SUHI ou estatísticas de índices reclamam de grades diferentes", "Mapa LCZ e raster de LST/índices não estão na mesma grade.", "Use o raster gerado pela ferramenta do plugin a partir do mesmo mapa LCZ. Não misture produtos de recortes diferentes."],
        ["Índice espectral não calculado", "Faltam bandas necessárias na pilha.", "Baixe novamente a cena incluindo os ativos exigidos, por exemplo <code>B11</code> para NDBI e MNDWI."],
        ["Pilha de LST sem bandas ou com poucas datas", "Nuvens, intervalo curto ou fonte inadequada para a região.", "Amplie o período, reduza a cobertura de nuvem ou troque a fonte (Sentinel-3 é global; GOES cobre as Américas)."],
        ["Erro de autenticação no CDS", "Configuração do QGIS sem a chave correta.", "Crie uma autenticação básica com a chave da API do CDS no campo de senha e selecione-a em <strong>CDS credentials</strong>."],
        ["Erro de autenticação no Earthdata", "Usuário ou senha incorretos.", "Atualize a configuração de autenticação básica com as credenciais do Earthdata e selecione-a em <strong>Earthdata credentials</strong>."],
        ["“Nenhuma banda” em Statistics of a gridded stack", "Band informada com nome ou número que não existe.", "Deixe <strong>Band</strong> vazio para agrupar todas, ou confira os nomes das bandas no GeoTIFF. As bandas são contadas a partir de 1."],
        ["Poluição GHAP com óxido de nitrogênio ausente", "O plugin expõe PM2.5, O3 e CO para GHAP; NO2 não está na lista.", "Use os poluentes disponíveis na interface ou consulte o LCZ4py diretamente para NO2."],
    ],
) + """
<h3>Estações, ICU e interpolação</h3>
""" + table(
    ["Sintoma", "Causa provável", "O que fazer"],
    [
        ["Nenhuma estação associada a uma classe LCZ", "Estações fora do raster, em pixels sem dado ou com coordenadas incorretas.", "Confira o CRS, os campos de latitude/longitude e se as estações estão dentro da área do mapa LCZ."],
        ["ICU sem pares urbano/rural", "Rede sem estações rurais ou urbanas válidas, ou todas em uma única classe.", "Revise o mapa e a distribuição das estações. Use <strong>Urban/rural definition</strong> = <code>manual</code> com listas explícitas se necessário."],
        ["Valores estranhos de percentil na SUHI", "Pixels frios de nuvem na referência rural, sobretudo em Sentinel-3.", "Prefira percentis a partir de 25, verifique <code>n_rural</code> e inspecione a distribuição da LST rural."],
        ["Krigagem com deriva falha ou cai para ordinária", "Menos de duas classes LCZ distintas entre as estações.", "Desmarque <strong>Use LCZ as drift</strong> ou verifique a classificação das estações."],
        ["ML + UCP falha por falta de estações", "Poucos grupos ou estações válidas por passo temporal.", "Aumente o período, agregue por dia, reduza o número de preditores ou use krigagem/RBF."],
        ["Interpolação muito lenta", "Série longa com centenas de passos temporais e krigagem por passo.", "Filtre o período, agregue por dia ou mês, reduza a resolução espacial ou teste IDW/RBF."],
    ],
) + """
<h3>Secas e métricas de estações</h3>
""" + table(
    ["Sintoma", "Causa provável", "O que fazer"],
    [
        ["SPI ou SPEI com muitas linhas vazias", "Menos observações que o mínimo por grupo ou datas ausentes.", "Verifique <strong>Minimum observations</strong>, aumente a série ou reduza o número de grupos."],
        ["SPEI reclama de PET ou temperatura", "Método escolhido não corresponde ao campo informado.", "Com <code>column</code>, informe o campo de PET; com <code>thornthwaite</code>, informe o campo de temperatura média."],
        ["Graus-hora parecem muito altos ou baixos", "Intervalo entre observações diferente de uma hora.", "Confira a frequência dos dados e a contagem de observações; o cálculo soma por observação."],
        ["DTR irrealista", "Poucas observações por dia ou dados sem ciclo diário completo.", "Use séries horárias ou de alta frequência; descarte dias com cobertura insuficiente."],
        ["UTCI não gera raster", "Todas as entradas foram valores constantes.", "Conecte ao menos um raster (por exemplo, temperatura do ar) para obter o raster UTCI; caso contrário, só a figura é gerada."],
    ],
) + note("dica", "Como pedir ajuda",
          "Ao abrir uma issue em <a href='https://github.com/ByMaxAnjos/LCZ4QGIS/issues'>github.com/ByMaxAnjos/LCZ4QGIS/issues</a>, informe a versão do plugin, do QGIS e do LCZ4py, o nome do algoritmo, os parâmetros usados e o trecho relevante de <em>Log Messages › LCZ4QGIS</em>. Evite anexar arquivos com credenciais ou dados sensíveis.") + """
"""

BOAS_PRATICAS = """
<p>As ferramentas do LCZ4QGIS automatizam aquisição, processamento e figuração. A qualidade dos resultados depende de decisões que ficam com quem analisa: escolha do mapa, período, fonte de satélite, método de interpolação, validação e forma de apresentar a incerteza.</p>

<h3>Escolha e documente o mapa LCZ</h3>
<p>O mapa global é um ponto de partida, não uma verdade local. Se o estudo exigir precisão para uma cidade específica, considere treinar um mapa próprio no LCZ Generator e comparar com o produto global. Registre a origem, a data de acesso e a versão do produto. Lembre que o pixel de 100 m é uma unidade de análise; não interprete uma estação isolada como representativa de todo o bairro.</p>

<h3>Não misture grandezas físicas</h3>
<p>Temperatura do ar medida a 2 m, LST de satélite, ICU de dossel e SUHI medem coisas diferentes. A mesma cidade pode ter SUHI forte ao meio-dia e ICU de dossel fraca ou até invertida em alguns horários. Apresente as duas separadamente, com a fonte e o horário de cada uma.</p>

<h3>Cuide da validação e da incerteza</h3>
<p>Mapas interpolados são modelos, não observações. Sempre rode a avaliação cruzada e reporte RMSE, MAE e, quando disponível, R², além do período e da resolução usados. Para Random Forest, observe o raster de incerteza e a importância dos preditores. Evite extrapolar para áreas sem estações próximas ou com UCP fora da faixa observada.</p>

<h3>Respeite o significado dos índices</h3>
<p>SPI e SPEI são padronizados em relação a um período de referência; compare apenas índices calculados com a mesma referência. O PDSI já vem calculado pelo TerraClimate. O UTCI do LCZ4py é uma aproximação simplificada; use-o para comparação relativa entre classes ou cenários, com dados meteorológicos coerentes. Graus-hora dependem da frequência das observações.</p>

<h3>Revise as figuras antes de publicar</h3>
<ul>
  <li>Verifique se o CRS é adequado: mapas em latitude/longitude não têm barra de escala, e medidas de distância ou escala pedem um CRS projetado.</li>
  <li>Use a paleta acessível (<strong>Use colour-blind palette</strong>) quando a figura depender de distinção entre classes ou for impressa em escala de cinza.</li>
  <li>Confira títulos, unidades, fonte dos dados, período e créditos. O LCZ4py inclui uma linha de crédito padrão; substitua ou complemente com a fonte do seu conjunto.</li>
  <li>Não use pizza ou rosca para 17 classes quando barras comunicam melhor as proporções.</li>
  <li>Exporte em resolução adequada (o renderizador estático usa 300 dpi ou mais) e guarde o GeoTIFF original usado na figura.</li>
</ul>

<h3>Cite dados e software</h3>
<p>Os produtos de entrada têm licenças e requisitos de citação próprios. Cite o mapa LCZ (Demuzere et al. 2022, ou o produto regional correspondente), o LCZ Generator quando usar um mapa próprio, as fontes de satélite (Sentinel-2, Sentinel-3, Landsat, GOES), os conjuntos climáticos (CHIRPS, ERA5-Land, TerraClimate, GHAP, MERRA-2, GHSL, WUMPOD, Meta/WRI) e os métodos (Stewart e Oke 2012; Anjos et al. 2025; Voogt e Oke 2003, entre outros). As referências completas estão no final do manual.</p>

<h3>Checklist de reprodutibilidade</h3>
""" + table(
    ["Item", "O que guardar"],
    [
        ["Ambiente", "Versões do QGIS, LCZ4QGIS e LCZ4py; origem do pacote instalado."],
        ["Mapa LCZ", "Produto, cidade ou polígono, data de acesso e arquivo GeoTIFF final."],
        ["Parâmetros", "Valores usados em cada algoritmo, inclusive opções avançadas e filtros de tempo."],
        ["Dados de entrada", "CSV de estações, cenas, datas, cobertura de nuvem e credenciais usadas (sem salvar senhas)."],
        ["Validação", "Tabelas de avaliação, métricas e eventuais exclusões de dados."],
        ["Saídas", "GeoTIFFs, CSV, figuras e relatórios HTML na pasta do projeto, não apenas no cache."],
        ["Referências", "Citações dos dados e métodos conforme as licenças de cada fonte."],
    ],
) + """
"""
