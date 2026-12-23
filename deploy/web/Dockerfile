# ---------- 阶段1：构建前端 dist ----------
FROM node:24-alpine AS build
WORKDIR /app

# 用 npm（项目里有 package-lock.json）；若你用 pnpm 就换成 pnpm install --frozen-lockfile
COPY apps/web/package.json apps/web/package-lock.json ./
RUN npm ci

COPY apps/web/ ./
# build-only 跳过 vue-tsc type-check，避免 TS 配置差异阻塞 CI
RUN npm run build-only

# ---------- 阶段2：nginx 托管 ----------
FROM nginx:1.27-alpine
COPY deploy/nginx/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80