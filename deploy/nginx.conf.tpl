server {
    listen 80;
    listen [::]:80;
    server_name museum.voue.cn;
    root /www/wwwroot/museum.voue.cn;

    # 静态资源
    location ~* \.(css|js|svg|png|webp|woff2|ttf|otf|ico)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    # 数据 JSON 短缓存
    location ^~ /data/ {
        expires 1h;
        add_header Cache-Control "public";
    }
    # .env 禁止访问
    location ~ /\.env { deny all; }

    location / {
        try_files $uri $uri/ @php;
    }

    location @php {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.2-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    }

    location = /sitemap.xml {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.2-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root/sitemap.php;
        fastcgi_param SCRIPT_NAME /sitemap.xml;
    }

    location = /about {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.2-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root/about.php;
        fastcgi_param SCRIPT_NAME /about;
    }

    location = /compare {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.2-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root/compare.php;
        fastcgi_param SCRIPT_NAME /compare;
    }

    location ~ ^/(egyptian|cuneiform|phagspa|uyghur|khitan|jurchen|sogdian)/?$ {
        include fastcgi_params;
        fastcgi_pass unix:/run/php/php8.2-fpm.sock;
        fastcgi_param SCRIPT_FILENAME $document_root/hall.php;
        fastcgi_param SCRIPT_NAME /hall.php;
    }
}
