const http = require('http');
const server = http.createServer((req, res) => {
  res.writeHead(200, {'Content-Type': 'text/html'});
  res.end('<h1>Hello from Lab 09.5 - version 2</h1>');
});
server.listen(process.env.PORT || 8080);
