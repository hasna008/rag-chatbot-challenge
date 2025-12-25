#!/bin/bash

set -e

case "$1" in
  build)
    echo "🔨 Building Docker containers..."
    docker-compose build --no-cache
    echo "✅ Build terminé!"
    ;;
  
  up)
    echo "🚀 Starting services..."
    docker-compose up -d
    echo "✅ Services démarrés!"
    echo ""
    echo "📍 Accès aux services:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend:  http://localhost:8000"
    echo ""
    echo "📋 Pour voir les logs: ./docker.sh logs"
    ;;
  
  down)
    echo "🛑 Stopping services..."
    docker-compose down
    echo "✅ Services arrêtés!"
    ;;
  
  ingest)
    echo "📥 Running document ingestion..."
    echo "⚠️  Cela peut prendre plusieurs minutes pour un PDF de 145 pages..."
    docker-compose run --rm backend python ingest.py
    echo "✅ Ingestion terminée!"
    ;;
  
  logs)
    echo "📋 Affichage des logs (Ctrl+C pour quitter)..."
    docker-compose logs -f
    ;;
  
  restart)
    echo "🔄 Redémarrage des services..."
    docker-compose restart
    echo "✅ Services redémarrés!"
    ;;
  
  clean)
    echo "🧹 Nettoyage complet..."
    docker-compose down -v
    echo "✅ Nettoyage terminé!"
    ;;
  
  *)
    echo "Usage: ./docker.sh {build|up|down|ingest|logs|restart|clean}"
    echo ""
    echo "Commandes disponibles:"
    echo "  build   - Construire les containers"
    echo "  up      - Démarrer les services"
    echo "  down    - Arrêter les services"
    echo "  ingest  - Ingérer le document PDF"
    echo "  logs    - Afficher les logs"
    echo "  restart - Redémarrer les services"
    echo "  clean   - Nettoyage complet (supprime les volumes)"
    exit 1
    ;;
esac