#!/usr/bin/env node
'use strict';

/* Monta o site publicado em public/ juntando as três camadas:
     view/           -> public/            (página, estilos e scripts)
     content/data/   -> public/data/       (JSONs da tabela e do glossário)
     agent/ui/       -> public/agent/      (painel do assistente, opcional)
   A função /api/agente não passa por aqui: a Vercel a publica a partir de api/.
   Uso: node scripts/build.js */

const fs = require('fs');
const path = require('path');

const raiz = path.join(__dirname, '..');
const saida = path.join(raiz, 'public');

const copias = [
    ['view', ''],
    ['content/data', 'data'],
    ['agent/ui', 'agent']
];

fs.rmSync(saida, { recursive: true, force: true });
for (const [de, para] of copias) {
    fs.cpSync(path.join(raiz, de), path.join(saida, para), { recursive: true });
}

let n = 0;
(function contar(d) {
    for (const e of fs.readdirSync(d, { withFileTypes: true })) {
        if (e.isDirectory()) contar(path.join(d, e.name)); else n++;
    }
})(saida);
console.log(`public/ pronto: ${n} arquivos`);
