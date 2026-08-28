#!/bin/bash

# 游愿平台部署脚本
# 使用方法: ./deploy.sh [环境] [操作]
# 环境: dev | staging | production
# 操作: build | up | down | restart | logs | status

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 默认值
ENV=${1:-dev}
ACTION=${2:-up}
COMPOSE_FILE="docker-compose.yml"

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查 Docker 是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
}

# 根据环境选择配置文件
select_compose_file() {
    case $ENV in
        dev)
            COMPOSE_FILE="docker-compose.yml"
            ;;
        staging)
            COMPOSE_FILE="docker-compose.staging.yml"
            ;;
        production)
            COMPOSE_FILE="docker-compose.prod.yml"
            ;;
        *)
            print_error "未知环境: $ENV"
            exit 1
            ;;
    esac

    if [ ! -f "$COMPOSE_FILE" ]; then
        print_warning "配置文件 $COMPOSE_FILE 不存在，使用默认配置"
        COMPOSE_FILE="docker-compose.yml"
    fi
}

# 构建镜像
build() {
    print_info "开始构建镜像..."
    docker-compose -f $COMPOSE_FILE build --no-cache
    print_success "镜像构建完成"
}

# 启动服务
up() {
    print_info "启动服务..."
    docker-compose -f $COMPOSE_FILE up -d
    print_success "服务启动完成"
    
    # 显示服务状态
    status
}

# 停止服务
down() {
    print_info "停止服务..."
    docker-compose -f $COMPOSE_FILE down
    print_success "服务已停止"
}

# 重启服务
restart() {
    print_info "重启服务..."
    docker-compose -f $COMPOSE_FILE restart
    print_success "服务重启完成"
}

# 查看日志
logs() {
    docker-compose -f $COMPOSE_FILE logs -f --tail=100
}

# 查看服务状态
status() {
    print_info "服务状态:"
    docker-compose -f $COMPOSE_FILE ps
}

# 初始化数据库
init_db() {
    print_info "初始化数据库..."
    
    # 等待数据库启动
    sleep 10
    
    # 运行数据库迁移
    docker-compose -f $COMPOSE_FILE exec backend alembic upgrade head
    
    # 初始化演示数据
    docker-compose -f $COMPOSE_FILE exec backend python -m app.seeds.birds
    
    print_success "数据库初始化完成"
}

# 备份数据库
backup_db() {
    print_info "备份数据库..."
    
    BACKUP_DIR="./backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p $BACKUP_DIR
    
    docker-compose -f $COMPOSE_FILE exec -T db pg_dump -U postgres postgres > $BACKUP_DIR/backup.sql
    
    print_success "数据库备份完成: $BACKUP_DIR/backup.sql"
}

# 恢复数据库
restore_db() {
    if [ -z "$3" ]; then
        print_error "请指定备份文件路径: ./deploy.sh $ENV restore /path/to/backup.sql"
        exit 1
    fi
    
    BACKUP_FILE=$3
    
    if [ ! -f "$BACKUP_FILE" ]; then
        print_error "备份文件不存在: $BACKUP_FILE"
        exit 1
    fi
    
    print_info "恢复数据库..."
    
    docker-compose -f $COMPOSE_FILE exec -T db psql -U postgres postgres < $BACKUP_FILE
    
    print_success "数据库恢复完成"
}

# 清理未使用的资源
cleanup() {
    print_info "清理未使用的资源..."
    docker system prune -f
    docker volume prune -f
    print_success "清理完成"
}

# 显示帮助
show_help() {
    echo "游愿平台部署脚本"
    echo ""
    echo "使用方法: ./deploy.sh [环境] [操作]"
    echo ""
    echo "环境:"
    echo "  dev         开发环境 (默认)"
    echo "  staging     预发布环境"
    echo "  production  生产环境"
    echo ""
    echo "操作:"
    echo "  build       构建镜像"
    echo "  up          启动服务 (默认)"
    echo "  down        停止服务"
    echo "  restart     重启服务"
    echo "  logs        查看日志"
    echo "  status      查看状态"
    echo "  init-db     初始化数据库"
    echo "  backup-db   备份数据库"
    echo "  restore-db  恢复数据库"
    echo "  cleanup     清理资源"
    echo "  help        显示帮助"
}

# 主函数
main() {
    check_docker
    select_compose_file

    case $ACTION in
        build)
            build
            ;;
        up)
            up
            ;;
        down)
            down
            ;;
        restart)
            restart
            ;;
        logs)
            logs
            ;;
        status)
            status
            ;;
        init-db)
            init_db
            ;;
        backup-db)
            backup_db
            ;;
        restore-db)
            restore_db "$@"
            ;;
        cleanup)
            cleanup
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知操作: $ACTION"
            show_help
            exit 1
            ;;
    esac
}

# 执行主函数
main
