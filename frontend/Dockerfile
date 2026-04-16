# Imagen Nginx liviana para servir el frontend
FROM nginx:alpine

# Eliminar la config default de Nginx
RUN rm /etc/nginx/conf.d/default.conf

# Copiar nuestra config con el proxy reverso al backend
COPY nginx.conf /etc/nginx/conf.d/

# Copiar los archivos del frontend
COPY index.html /usr/share/nginx/html/
COPY css/ /usr/share/nginx/html/css/
COPY js/ /usr/share/nginx/html/js/

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
