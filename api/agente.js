'use strict';

/* A Vercel só publica funções que estão em api/ na raiz do projeto.
   Este arquivo apenas expõe /api/agente; o código do assistente fica em
   agent/server/. */

module.exports = require('../agent/server/agente.js');
