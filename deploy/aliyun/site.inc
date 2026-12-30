root /srv/chlors.cn/current;
index index.html;
absolute_redirect off;
charset utf-8;

add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
add_header Content-Security-Policy-Report-Only "default-src 'self'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; object-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://cdn.simpleicons.org https://serversideup.net; media-src 'self'; connect-src 'self' https://status.chlors.cn" always;

location = /console { return 302 https://chlors-s-home-page.pages.dev/console/; }
location ^~ /console/ { return 302 https://chlors-s-home-page.pages.dev$request_uri; }
location ^~ /api/ { return 404; }
location ^~ /_astro/ { expires 365d; try_files $uri =404; }
location ~ \.lrc$ { default_type text/plain; }
location ~ \.ttf$ { default_type font/ttf; }
location ~ \.glb$ { default_type model/gltf-binary; }
location ~ \.wav$ { default_type audio/wav; }
location / { try_files $uri $uri/ $uri.html =404; }
