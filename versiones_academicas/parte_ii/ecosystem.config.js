const path = require('node:path');
module.exports = { apps: [{
  name: 'ecoraee', cwd: __dirname,
  script: path.join(__dirname, '.venv/bin/fastapi'),
  args: 'run backend/app/main.py --host 127.0.0.1 --port 8000',
  interpreter: 'none', autorestart: true, restart_delay: 3000,
  env: { ENVIRONMENT: 'production' }
}] };
