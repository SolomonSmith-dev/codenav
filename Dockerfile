# One process: nginx serving the built static app.
# The image holds the app only. Snapshot bundles come from ./data, bind-mounted at /data.
# Build web/dist first: npm --prefix web run build
FROM nginx:stable-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY web/dist /usr/share/nginx/html
EXPOSE 8080
