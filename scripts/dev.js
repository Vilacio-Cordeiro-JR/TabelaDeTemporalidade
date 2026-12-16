#!/usr/bin/env node
'use strict';

/* Servidor local para desenvolvimento, sem dependências.
   Monta public/ (scripts/build.js), serve os arquivos e responde /api/agente
   com a mesma função usada na Vercel. Para o assistente responder, defina
   LLM_API_KEY no ambiente; sem ela o site funciona só com a busca local.
   Uso: node scripts/dev.js [porta] */

const http = require('http');
const fs = require('fs');
const path = require('path');

require('./build.js');

const raiz = path.join(__dirname, '..', 'public');
const porta = Number(process.argv[2]) || 3000;
const agente = require('../api/agente.js');
const tipos = {
    '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
    '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
    '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon'
};

http.createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname === '/api/agente') {
        return agente(req, res);
    }
    let arq = path.normalize(path.join(raiz, decodeURIComponent(url.pathname)));
    if (!arq.startsWith(raiz)) { res.statusCode = 403; return res.end(); }
    if (fs.existsSync(arq) && fs.statSync(arq).isDirectory()) arq = path.join(arq, 'index.html');
    fs.readFile(arq, (err, dados) => {
        if (err) { res.statusCode = 404; return res.end('Não encontrado'); }
        res.setHeader('Content-Type', tipos[path.extname(arq)] || 'application/octet-stream');
        res.end(dados);
    });
}).listen(porta, () => console.log(`http://localhost:${porta}`));
