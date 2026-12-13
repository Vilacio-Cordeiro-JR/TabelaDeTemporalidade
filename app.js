'use strict';

/* ==========================================================================
   Tabela de Temporalidade e Destinação de Documentos
   ========================================================================== */

const LABELS = {
    vigencia: 'Prazo de vigência',
    arquivo: 'Prazo no arquivo',
    permanente: 'Guarda permanente',
    eliminacao: 'Eliminação',
    obs: 'Observações',
    destinacao: 'Destinação final'
};

// A pesquisa (palavras vazias, pesos e níveis de resultado) fica em search.js.
// O app só chama o motor de busca: índice, glossário, pontuação e destaque ficam lá.
const Search = window.TTDSearch.engine;
const { TIERS } = window.TTDSearch;

const MOBILE_QUERY = window.matchMedia('(max-width: 899px)');

let treeData = null;
let activeSelectionPath = [];
let currentView = 'cascade';
let searchTerms = [];
let searchResults = [];
let searchMeta = { ignored: [], partial: false, intent: null };
let viewBeforeSearch = null;
let favoriteDocs = new Set(JSON.parse(localStorage.getItem('fav_docs') || '[]'));
let showingFavoritesOnly = false;

const allDocs = [];
const folderState = new Map();

const $ = (id) => document.getElementById(id);

/* ---------- Utilidades e Algoritmos de Busca ---------- */

const esc = window.TTDSearch.esc;

const hasDoc = (node) => node.documento !== null && node.documento !== undefined;
const hasKids = (node) => Array.isArray(node.filhos) && node.filhos.length > 0;
const hasNumericCode = (cod) => /\d/.test(cod || '');

function nodeLabel(node) {
    return hasNumericCode(node.cod) ? `${node.cod} – ${node.descricao}` : node.descricao;
}

function formatPrazo(value) {
    const t = String(value ?? '').trim();
    if (!t || t === '-') return '—';
    if (/^\d+$/.test(t)) return `${t} ${t === '1' ? 'ano' : 'anos'}`;
    return t;
}

function plural(n, one, many) {
    return `${n.toLocaleString('pt-BR')} ${n === 1 ? one : many}`;
}

function toggleFavorite(code) {
    if (favoriteDocs.has(code)) {
        favoriteDocs.delete(code);
    } else {
        favoriteDocs.add(code);
    }
    localStorage.setItem('fav_docs', JSON.stringify(Array.from(favoriteDocs)));
    renderApp();
}

function indexTree(node, parent = null) {
    node._parent = parent;
    node._id = String(indexTree.counter++);
    if (hasDoc(node)) {
        allDocs.push(node);
    }
    node._docs = hasDoc(node) ? 1 : 0;
    (node.filhos || []).forEach((child) => {
        indexTree(child, node);
        node._docs += child._docs;
    });
}
indexTree.counter = 0;

function pathTo(node) {
    const path = [];
    for (let n = node; n; n = n._parent) path.unshift(n);
    return path;
}

function currentNode() {
    return activeSelectionPath[activeSelectionPath.length - 1];
}

/* ---------- Inicialização ---------- */

document.addEventListener('DOMContentLoaded', () => {
    bindEvents();
    $('cascadeWrapper').innerHTML = '<div class="notice"><p>Carregando tabela…</p></div>';

    fetch('arvore_temporalidade.json')
        .then((response) => {
            if (!response.ok) throw new Error('Erro ao carregar dados da árvore.');
            return response.json();
        })
        .then((data) => {
            treeData = data;
            indexTree(treeData);
            // Pastas acima da folha (sem a raiz e sem "Área Meio/Fim").
            Search.init(allDocs, (doc) => pathTo(doc).slice(2, -1).map((n) => n.descricao))
                .then((ok) => {
                    // Glossário chegou: refaz a busca em andamento e mostra os detalhes.
                    if (ok) {
                        $('searchInput').placeholder = 'Código, tipologia, sinônimo ou pergunta (ex.: posso eliminar folha de ponto?)';
                        if (searchTerms.length) handleSearch($('searchInput').value);
                        else renderApp();
                    }
                });
            activeSelectionPath = [treeData];
            switchView('cascade');
        })
        .catch((error) => {
            console.error(error);
            $('breadcrumbBar').innerHTML = '';
            $('cascadeWrapper').innerHTML = `
                <div class="notice">
                    <p><strong>Erro ao carregar a tabela.</strong></p>
                    <p>Certifique-se de que o arquivo <em>arvore_temporalidade.json</em> esteja presente na mesma pasta.</p>
                </div>`;
        });
});

/* ---------- Eventos ---------- */

function bindEvents() {
    $('btnViewCascade').addEventListener('click', () => {
        showingFavoritesOnly = false;
        switchView('cascade');
    });

    $('btnViewList').addEventListener('click', () => {
        showingFavoritesOnly = false;
        switchView('list');
    });

    $('btnViewFav').addEventListener('click', () => {
        showingFavoritesOnly = true;
        switchView('list');
    });

    let timer = null;
    $('searchInput').addEventListener('input', (e) => {
        clearTimeout(timer);
        const value = e.target.value;
        timer = setTimeout(() => handleSearch(value), 200);
    });

    $('breadcrumbBar').addEventListener('click', (e) => {
        const btn = e.target.closest('[data-depth]');
        if (btn) jumpToDepth(Number(btn.dataset.depth));
    });

    document.addEventListener('click', (e) => {
        const favBtn = e.target.closest('[data-fav]');
        if (favBtn) {
            e.stopPropagation();
            toggleFavorite(favBtn.dataset.fav);
        }
    });

    $('cascadeWrapper').addEventListener('click', (e) => {
        const block = e.target.closest('[data-idx]');
        if (!block) return;
        const depth = Number(block.dataset.depth);
        const child = activeSelectionPath[depth].filhos[Number(block.dataset.idx)];
        const wasOpen = activeSelectionPath[depth + 1] === child;

        activeSelectionPath = activeSelectionPath.slice(0, depth + 1);
        if (!wasOpen && hasKids(child)) activeSelectionPath.push(child);
        renderApp();
    });

    $('listViewWrapper').addEventListener('click', (e) => {
        const toggle = e.target.closest('[data-toggle]');
        if (toggle) {
            const id = toggle.dataset.toggle;
            folderState.set(id, toggle.getAttribute('aria-expanded') !== 'true');
            return renderListView();
        }
        const action = e.target.closest('[data-action]');
        if (!action) return;
        if (action.dataset.action === 'clear-search') return clearSearch();
        setAllFolders(currentNode(), action.dataset.action === 'expand');
        renderListView();
    });

    const onBreakpoint = () => { if (treeData) renderApp(); };
    if (MOBILE_QUERY.addEventListener) MOBILE_QUERY.addEventListener('change', onBreakpoint);
    else MOBILE_QUERY.addListener(onBreakpoint);
}

/* ---------- Renderização & Navegação ---------- */

function switchView(view) {
    currentView = view;
    
    const isSearching = searchTerms.length > 0;
    const isCascade = view === 'cascade' && !showingFavoritesOnly && !isSearching;

    $('btnViewCascade').classList.toggle('is-active', isCascade);
    $('btnViewCascade').setAttribute('aria-pressed', String(isCascade));
    
    $('btnViewList').classList.toggle('is-active', (view === 'list' || isSearching) && !showingFavoritesOnly);
    $('btnViewList').setAttribute('aria-pressed', String((view === 'list' || isSearching) && !showingFavoritesOnly));

    $('btnViewFav').classList.toggle('is-active', showingFavoritesOnly);
    $('btnViewFav').setAttribute('aria-pressed', String(showingFavoritesOnly));

    $('cascadeWrapper').hidden = !isCascade;
    $('listViewWrapper').hidden = isCascade;

    renderApp();
}

function updateStatus() {
    $('statusTotal').textContent = plural(allDocs.length, 'tipologia documental', 'tipologias documentais');
    $('statusFav').textContent = plural(favoriteDocs.size, 'favorito', 'favoritos');
}

function renderApp() {
    updateStatus();
    renderBreadcrumb();
    if (showingFavoritesOnly) {
        renderFavoritesView();
    } else if (currentView === 'cascade' && searchTerms.length === 0) {
        renderCascade();
    } else {
        renderListView();
    }
}

function jumpToDepth(depth) {
    activeSelectionPath = activeSelectionPath.slice(0, depth + 1);
    renderApp();
}

function renderBreadcrumb() {
    const bar = $('breadcrumbBar');
    const last = activeSelectionPath.length - 1;

    bar.innerHTML = activeSelectionPath.map((node, i) => {
        const name = i === 0 ? 'Início' : nodeLabel(node);
        if (i === last) {
            return `<span class="crumb crumb--current" title="${esc(name)}" aria-current="page">${esc(name)}</span>`;
        }
        return `<button type="button" class="crumb" data-depth="${i}" title="${esc(name)}">${esc(name)}</button>` +
               '<span class="crumb-sep" aria-hidden="true">/</span>';
    }).join('');

    bar.scrollLeft = bar.scrollWidth;
}

/* ---------- Componentes da Interface ---------- */

function highlight(text, active) {
    return active ? Search.highlight(text) : esc(text);
}

function glossaryHtml(node) {
    const g = Search.entry(node.cod);
    if (!g) return '';
    const kws = (g.palavras_chave || []).map((k) =>
        `<li title="peso ${esc(k.peso)}"><span>${esc(k.termo)}</span><small>${esc(Number(k.peso).toFixed(2))}</small></li>`).join('');
    const sins = (g.sinonimos || []).map((t) => `<li>${esc(t)}</li>`).join('');
    return `
        <details class="doc__gloss">
            <summary>Glossário: ${esc(g.especie || 'tipologia')}</summary>
            <p class="gloss__desc">${esc(g.descricao)}</p>
            ${sins ? `<p class="gloss__label">Sinônimos</p><ul class="gloss__syn">${sins}</ul>` : ''}
            ${kws ? `<p class="gloss__label">Palavras-chave</p><ul class="gloss__kw">${kws}</ul>` : ''}
            ${g.fonte_definicao ? `<p class="gloss__src">Fonte da definição: ${esc(g.fonte_definicao)}</p>` : ''}
        </details>`;
}

function docHtml(node, terms = false) {
    const d = node.documento;
    const perm = !d.eliminacao;
    const isFav = favoriteDocs.has(node.cod);

    return `
        <article class="doc ${perm ? 'doc--perm' : 'doc--elim'}">
            <header class="doc__top">
                <span class="doc__cod">${highlight(node.cod, terms)}</span>
                <button type="button" class="btn-fav ${isFav ? 'is-fav' : ''}" data-fav="${esc(node.cod)}" aria-pressed="${isFav}" title="${isFav ? 'Remover dos favoritos' : 'Adicionar aos favoritos'}">${isFav ? '★' : '☆'}</button>
            </header>
            <h3 class="doc__title">${highlight(node.descricao, terms)}</h3>
            <dl class="doc__fields">
                <div><dt>${LABELS.vigencia}</dt><dd>${esc(formatPrazo(d.prazo_vigencia))}</dd></div>
                <div><dt>${LABELS.arquivo}</dt><dd>${esc(formatPrazo(d.unidade_atribuicao_arquivistica))}</dd></div>
                <div><dt>${LABELS.destinacao}</dt><dd class="dest ${perm ? 'dest--perm' : 'dest--elim'}">${perm ? LABELS.permanente : LABELS.eliminacao}</dd></div>
            </dl>
            ${d.obs ? `<p class="doc__obs"><span>${LABELS.obs}</span>${highlight(d.obs, terms)}</p>` : ''}
            ${glossaryHtml(node)}
        </article>`;
}

/* ---------- Visão em Cascata (Desktop: Container Único / Mobile: Expansão Vertical) ---------- */

function blockHtml(child, index, depth, selected) {
    const navigable = hasKids(child);
    const tag = navigable ? 'button' : 'div';
    const attrs = navigable 
        ? ` type="button" data-depth="${depth}" data-idx="${index}" aria-expanded="${selected}" title="${esc(nodeLabel(child))}"` 
        : ` title="${esc(nodeLabel(child))}"`;
    
    const cod = hasNumericCode(child.cod) ? `<span class="nodeblk__cod">${esc(child.cod)}</span>` : '';
    const icon = selected ? ' ico--open' : '';
    
    const count = navigable 
        ? `<span class="nodeblk__n" title="${plural(child.filhos.length, 'item', 'itens')}">${child.filhos.length}</span>` 
        : '';
    const arrow = navigable ? `<span class="nodeblk__arrow">›</span>` : '';

    return `
        <${tag} class="nodeblk${selected ? ' is-selected' : ''}"${attrs}>
            <span class="nodeblk__main">
                <span class="ico${icon}" aria-hidden="true"></span>
                ${cod}
                <span class="nodeblk__desc">${esc(child.descricao)}</span>
            </span>
            <span class="nodeblk__right">
                ${count}
                ${arrow}
            </span>
        </${tag}>`;
}

function cascadeColumnHtml(parent, depth) {
    const kids = parent.filhos || [];
    const selectedChild = activeSelectionPath[depth + 1];
    const isDocColumn = kids.some(hasDoc);

    const items = kids.map((child, index) => {
        if (hasDoc(child)) {
            return `<li class="tn tn--doc">${docHtml(child)}</li>`;
        }
        const isSelected = child === selectedChild;
        return `<li class="tn">${blockHtml(child, index, depth, isSelected)}</li>`;
    });

    const title = depth === 0 ? 'Plano de classificação' : nodeLabel(parent);
    return `<ul class="tg tg--depth-${depth}${isDocColumn ? ' tg--docs' : ''}" data-title="${esc(title)}">${items.join('')}</ul>`;
}

function renderCascade() {
    const wrap = $('cascadeWrapper');
    if (!activeSelectionPath.length) return;

    // Mobile: Renderiza pastas sanfonadas expandindo para baixo
    if (MOBILE_QUERY.matches) {
        const buildMobileBranch = (parent, depth) => {
            const kids = parent.filhos || [];
            const selectedChild = activeSelectionPath[depth + 1];

            const items = kids.map((child, index) => {
                if (hasDoc(child)) {
                    return `<li class="tn tn--doc">${docHtml(child)}</li>`;
                }

                const isSelected = child === selectedChild;
                const hasSubBranch = isSelected && hasKids(child);

                return `
                    <li class="tn">
                        ${blockHtml(child, index, depth, isSelected)}
                        ${hasSubBranch ? buildMobileBranch(child, depth + 1) : ''}
                    </li>`;
            });

            return `<ul class="tg tg--mobile tg--depth-${depth}">${items.join('')}</ul>`;
        };

        wrap.innerHTML = buildMobileBranch(activeSelectionPath[0], 0);
        return;
    }

    // Desktop: Renderiza colunas lado a lado dentro do container único
    const columnsHtml = activeSelectionPath.map((node, depth) => {
        if (hasKids(node)) {
            return cascadeColumnHtml(node, depth);
        }
        return '';
    }).join('');

    wrap.innerHTML = columnsHtml;

    requestAnimationFrame(() => {
        wrap.scrollLeft = wrap.scrollWidth;
    });
}

/* ---------- Visão em Lista / Árvore Expandível ---------- */

function isOpen(node, level) {
    return folderState.has(node._id) ? folderState.get(node._id) : level === 1;
}

function setAllFolders(node, open) {
    (node.filhos || []).forEach((child) => {
        if (hasKids(child) && !hasDoc(child)) folderState.set(child._id, open);
        setAllFolders(child, open);
    });
}

function listNodeHtml(node, level) {
    if (hasDoc(node)) return docHtml(node);
    if (!hasKids(node)) return '';

    const open = isOpen(node, level);
    const cod = hasNumericCode(node.cod) ? `<span class="folder__cod">${esc(node.cod)}</span>` : '';
    const icon = open ? ' ico--open' : '';

    return `
        <section class="folder folder--l${Math.min(level, 3)}">
            <button type="button" class="folder__head" data-toggle="${node._id}" aria-expanded="${open}">
                <span class="folder__main">
                    <span class="ico${icon}" aria-hidden="true"></span>
                    ${cod}
                    <span class="folder__name">${esc(node.descricao)}</span>
                </span>
                <span class="folder__count">${plural(node.filhos.length, 'item', 'itens')}</span>
                <span class="folder__toggle" aria-hidden="true">${open ? '−' : '+'}</span>
            </button>
            ${open ? `<div class="folder__children">${node.filhos.map((c) => listNodeHtml(c, level + 1)).join('')}</div>` : ''}
        </section>`;
}

function renderListView() {
    if (searchTerms.length) return renderSearchResults();

    const container = $('listViewWrapper');
    const node = currentNode();
    const title = node === treeData ? 'Todas as áreas' : node.descricao;

    container.innerHTML = `
        <div class="list-inner">
            <div class="list-head">
                <div>
                    <h2 class="list-head__title">${esc(title)}</h2>
                    <p class="list-head__hint">${plural(node._docs, 'documento', 'documentos')}. Use as pastas para abrir ou fechar cada grupo.</p>
                </div>
                <div class="list-actions">
                    <button type="button" class="btn" data-action="expand">Expandir tudo</button>
                    <button type="button" class="btn" data-action="collapse">Recolher tudo</button>
                </div>
            </div>
            <div class="tree">${(node.filhos || []).map((c) => listNodeHtml(c, 1)).join('')}</div>
        </div>`;
}

function renderFavoritesView() {
    const container = $('listViewWrapper');
    const favs = allDocs.filter((d) => favoriteDocs.has(d.cod));

    const body = favs.length
        ? `<div class="results">${favs.map(resultHtml).join('')}</div>`
        : `<div class="notice">
               <p>Nenhuma tipologia favoritada ainda.</p>
               <p>Clique na estrela (☆) ao lado de qualquer folha/documento para adicioná-la aqui.</p>
           </div>`;

    container.innerHTML = `
        <div class="list-inner">
            <div class="list-head">
                <div>
                    <h2 class="list-head__title">Tipologias Favoritas</h2>
                    <p class="list-head__hint">${plural(favs.length, 'documento favoritado', 'documentos favoritados')}.</p>
                </div>
            </div>
            ${body}
        </div>`;
}

/* ---------- Mecanismo de Pesquisa ---------- */

function viaHtml(via) {
    if (!via) return '';
    return `<p class="result__via">Encontrado pelo glossário: ${esc(via.tipo)} “${Search.highlight(via.texto)}”</p>`;
}

function resultHtml(doc, via = null) {
    const folders = pathTo(doc).slice(1, -1).map((n) => esc(nodeLabel(n))).join(' › ');
    return `
        <div class="result">
            <p class="result__path">${folders}</p>
            ${viaHtml(via)}
            ${docHtml(doc, searchTerms)}
        </div>`;
}

function resultsHtml() {
    return TIERS.map((tier) => {
        const docs = searchResults.filter((r) => r.tier === tier.key);
        if (!docs.length) return '';
        return `
            <section class="result-group result-group--${tier.key}">
                <h3 class="result-group__title">
                    <span>${esc(tier.label)}</span>
                    <span class="result-group__count">${plural(docs.length, 'documento', 'documentos')}</span>
                </h3>
                <div class="results">${docs.map((r) => resultHtml(r.doc, r.tier === 'all-title' || r.tier === 'cod' ? null : r.via)).join('')}</div>
            </section>`;
    }).join('');
}

function searchHintHtml() {
    const parts = [];
    if (searchMeta.ignored.length) {
        const list = [...new Set(searchMeta.ignored)].map((w) => `“${esc(w)}”`).join(', ');
        parts.push(`Palavras ignoradas por serem muito comuns: ${list}.`);
    }
    const intent = searchMeta.intent;
    if (intent && intent.destino) {
        parts.push(intent.destino === 'eliminacao'
            ? 'Entendi que você quer saber o que pode ser eliminado: as folhas com destinação “Eliminação” vêm primeiro.'
            : 'Entendi que você procura guarda permanente: as folhas com destinação “Guarda permanente” vêm primeiro.');
    }
    if (intent && intent.prazo) {
        parts.push('O prazo de vigência, o prazo no arquivo e a destinação aparecem em cada resultado.');
    }
    if (!Search.hasGlossary()) {
        parts.push('Glossário não carregado: pesquisando só pela tabela.');
    }
    if (searchMeta.partial) {
        parts.push('Nenhuma folha tem todas as palavras-chave; mostrando as mais próximas.');
    }
    return parts.length ? `<p class="list-head__hint list-head__hint--search">${parts.join(' ')}</p>` : '';
}

function renderSearchResults() {
    const container = $('listViewWrapper');
    const total = searchResults.length;
    const typed = $('searchInput').value.trim();

    const body = total
        ? resultsHtml()
        : `<div class="notice">
               <p>Nenhum documento encontrado para <strong>“${esc(typed)}”</strong>.</p>
               <p>Tente outro termo, sinônimo ou código.</p>
           </div>`;

    container.innerHTML = `
        <div class="list-inner">
            <div class="list-head">
                <div>
                    <h2 class="list-head__title">Resultados da busca</h2>
                    <p class="list-head__hint">${plural(total, 'documento encontrado', 'documentos encontrados')} para “${esc(typed)}”.</p>
                    ${searchHintHtml()}
                </div>
                <div class="list-actions">
                    <button type="button" class="btn" data-action="clear-search">Limpar busca</button>
                </div>
            </div>
            ${body}
        </div>`;

    container.scrollTop = 0;
}

function clearSearch() {
    $('searchInput').value = '';
    handleSearch('');
}

function handleSearch(query) {
    if (!treeData) return;
    const status = $('searchStatus');
    const outcome = Search.query(query);

    searchTerms = outcome ? query.trim().split(/\s+/).filter(Boolean) : [];

    if (!searchTerms.length) {
        searchResults = [];
        Search.clear();
        status.textContent = '';
        if (viewBeforeSearch) {
            const previous = viewBeforeSearch;
            viewBeforeSearch = null;
            switchView(previous);
        } else {
            switchView(currentView);
        }
        return;
    }

    if (!viewBeforeSearch) {
        viewBeforeSearch = currentView;
    }

    searchResults = outcome.results;
    searchMeta = { ignored: outcome.parsed.ignored, partial: outcome.partial, intent: outcome.parsed.intent };

    status.textContent = searchResults.length
        ? plural(searchResults.length, 'resultado', 'resultados') + '.'
        : 'Nenhum documento encontrado.';

    // Oculta obrigatoriamente a cascata durante a busca
    $('cascadeWrapper').hidden = true;
    $('listViewWrapper').hidden = false;

    renderSearchResults();
}
