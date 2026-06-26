const express = require('express');
const axios = require('axios');

const router = express.Router();
const AGENTS_URL = process.env.AGENTS_URL || 'http://localhost:8011';

async function forwardToAgents(method, path, body = null) {
  const config = {
    method,
    url: `${AGENTS_URL}${path}`,
    headers: { 'Content-Type': 'application/json' },
  };
  if (body) config.data = body;
  const response = await axios(config);
  return response.data;
}

router.get('/metrics', async (req, res) => {
  try {
    const result = await forwardToAgents('get', '/observability/metrics');
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy observability metrics', detail: error.message });
  }
});

router.get('/logs/analysis', async (req, res) => {
  try {
    const result = await forwardToAgents('get', '/observability/logs/analysis');
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy logs analysis', detail: error.message });
  }
});

router.get('/logs/raw', async (req, res) => {
  try {
    const result = await forwardToAgents('get', '/observability/logs/raw');
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy logs raw', detail: error.message });
  }
});

router.delete('/logs', async (req, res) => {
  try {
    const result = await forwardToAgents('delete', '/observability/logs');
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy clear logs', detail: error.message });
  }
});

router.get('/security/stats', async (req, res) => {
  try {
    const result = await forwardToAgents('get', '/observability/security/stats');
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy security stats', detail: error.message });
  }
});

router.post('/test-run', async (req, res) => {
  try {
    const result = await forwardToAgents('post', '/observability/test-run', req.body);
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy test-run', detail: error.message });
  }
});

router.post('/test-batch', async (req, res) => {
  try {
    const result = await forwardToAgents('post', '/observability/test-batch', req.body);
    return res.json(result);
  } catch (error) {
    return res.status(500).json({ error: 'Error proxy test-batch', detail: error.message });
  }
});

module.exports = router;    