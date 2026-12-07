import React, { useRef, useEffect, useState, useCallback } from 'react';
import ForceGraph2D from 'react-force-graph-2d';

const TopologyGraph = ({ data, onNodeClick }) => {
  const graphRef = useRef();
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });
  const [hoveredNode, setHoveredNode] = useState(null);

  // Adapter la taille du graphe au conteneur
  useEffect(() => {
    const updateDimensions = () => {
      const container = graphRef.current?.parentElement;
      if (container) {
        setDimensions({
          width: container.clientWidth,
          height: Math.max(500, window.innerHeight - 300)
        });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  // Couleurs par type d'appareil
  const getNodeColor = (node) => {
    const colors = {
      'switch': '#FF6B00',      // Orange
      'router': '#3B82F6',      // Bleu
      'server': '#10B981',      // Vert
      'workstation': '#8B5CF6', // Violet
      'firewall': '#EF4444',    // Rouge
      'database': '#F59E0B',    // Jaune
      'webserver': '#06B6D4',   // Cyan
      'unknown': '#6B7280'      // Gris
    };
    return colors[node.device_type] || colors.unknown;
  };

  // Taille des nœuds par importance
  const getNodeSize = (node) => {
    const sizes = {
      'router': 12,
      'firewall': 12,
      'switch': 10,
      'server': 8,
      'database': 8,
      'webserver': 8,
      'workstation': 6,
      'unknown': 6
    };
    return sizes[node.device_type] || 6;
  };

  // Dessin personnalisé des nœuds
  const paintNode = useCallback((node, ctx, globalScale) => {
    const size = getNodeSize(node);
    const color = getNodeColor(node);
    const isHovered = hoveredNode?.id === node.id;

    // Ombre pour les nœuds survolés
    if (isHovered) {
      ctx.shadowColor = color;
      ctx.shadowBlur = 20;
    }

    // Cercle principal
    ctx.beginPath();
    ctx.arc(node.x, node.y, size, 0, 2 * Math.PI);
    ctx.fillStyle = color;
    ctx.fill();

    // Bordure
    ctx.strokeStyle = node.status === 'up' || node.status === 'online' ? '#10B981' : '#EF4444';
    ctx.lineWidth = isHovered ? 3 : 2;
    ctx.stroke();

    // Anneau de pulsation pour les appareils en ligne
    if (node.status === 'up' || node.status === 'online') {
      ctx.beginPath();
      ctx.arc(node.x, node.y, size + 3, 0, 2 * Math.PI);
      ctx.strokeStyle = color + '40';
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    // Réinitialiser l'ombre
    ctx.shadowBlur = 0;

    // Label (nom d'hôte)
    if (globalScale >= 1.5 || isHovered) {
      const label = node.hostname || node.id;
      const fontSize = Math.max(10 / globalScale, 3);
      ctx.font = `${fontSize}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      
      // Fond du label
      const textWidth = ctx.measureText(label).width;
      ctx.fillStyle = 'rgba(26, 26, 26, 0.9)';
      ctx.fillRect(
        node.x - textWidth / 2 - 2,
        node.y + size + 2,
        textWidth + 4,
        fontSize + 4
      );
      
      // Texte
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText(label, node.x, node.y + size + fontSize / 2 + 4);
    }

    // Indicateur de port ouvert
    if (node.open_ports?.length > 0) {
      ctx.beginPath();
      ctx.arc(node.x + size - 2, node.y - size + 2, 3, 0, 2 * Math.PI);
      ctx.fillStyle = '#F59E0B';
      ctx.fill();
    }
  }, [hoveredNode]);

  // Dessin des liens
  const paintLink = useCallback((link, ctx, globalScale) => {
    const start = link.source;
    const end = link.target;
    
    if (!start.x || !end.x) return;

    // Couleur selon le type de connexion
    const linkColors = {
      'subnet': '#FF6B00',
      'traceroute': '#3B82F6',
      'trunk': '#10B981',
      'access': '#8B5CF6',
      'unknown': '#6B7280'
    };
    
    ctx.strokeStyle = linkColors[link.type] || linkColors.unknown;
    ctx.lineWidth = 1.5;
    ctx.globalAlpha = 0.5;

    // Ligne
    ctx.beginPath();
    ctx.moveTo(start.x, start.y);
    ctx.lineTo(end.x, end.y);
    ctx.stroke();

    // Flèche directionnelle
    const arrowLength = 6;
    const arrowWidth = 3;
    const angle = Math.atan2(end.y - start.y, end.x - start.x);
    
    ctx.beginPath();
    ctx.moveTo(end.x, end.y);
    ctx.lineTo(
      end.x - arrowLength * Math.cos(angle - Math.PI / 6),
      end.y - arrowLength * Math.sin(angle - Math.PI / 6)
    );
    ctx.lineTo(
      end.x - arrowLength * Math.cos(angle + Math.PI / 6),
      end.y - arrowLength * Math.sin(angle + Math.PI / 6)
    );
    ctx.closePath();
    ctx.fillStyle = linkColors[link.type] || linkColors.unknown;
    ctx.fill();
    
    ctx.globalAlpha = 1;
  }, []);

  // Initialiser le graphe
  useEffect(() => {
    if (graphRef.current && data) {
      // Configurer les forces
      graphRef.current.d3Force('charge').strength(-300);
      graphRef.current.d3Force('link').distance(100);
      
      // Centrer le graphe
      setTimeout(() => {
        graphRef.current.zoomToFit(400, 50);
      }, 500);
    }
  }, [data]);

  if (!data || !data.nodes || data.nodes.length === 0) {
    return (
      <div className="flex items-center justify-center h-96 bg-dark-300 rounded-lg border border-dark-100">
        <p className="text-light-400">Aucune donnée de topologie disponible</p>
      </div>
    );
  }

  return (
    <div className="relative bg-dark-300 rounded-lg overflow-hidden border border-dark-100">
      <ForceGraph2D
        ref={graphRef}
        graphData={data}
        width={dimensions.width}
        height={dimensions.height}
        backgroundColor="#1A1A1A"
        
        // Nœuds
        nodeCanvasObject={paintNode}
        nodePointerAreaPaint={(node, color, ctx) => {
          const size = getNodeSize(node);
          ctx.fillStyle = color;
          ctx.beginPath();
          ctx.arc(node.x, node.y, size + 5, 0, 2 * Math.PI);
          ctx.fill();
        }}
        
        // Liens
        linkCanvasObject={paintLink}
        linkDirectionalArrowLength={0}
        
        // Interactions
        onNodeClick={(node) => onNodeClick && onNodeClick(node)}
        onNodeHover={(node) => setHoveredNode(node)}
        
        // Contrôles
        enableNodeDrag={true}
        enableZoomInteraction={true}
        enablePanInteraction={true}
        cooldownTicks={100}
        d3AlphaDecay={0.02}
        d3VelocityDecay={0.3}
        
        // Performance
        warmupTicks={50}
      />
      
      {/* Légende */}
      <div className="absolute top-4 right-4 bg-dark-200/90 backdrop-blur-sm rounded-lg p-3 border border-dark-100">
        <p className="text-white text-xs font-semibold mb-2">Légende</p>
        <div className="space-y-1">
          {[
            { type: 'router', label: 'Routeur', color: '#3B82F6' },
            { type: 'switch', label: 'Switch', color: '#FF6B00' },
            { type: 'server', label: 'Serveur', color: '#10B981' },
            { type: 'firewall', label: 'Firewall', color: '#EF4444' },
            { type: 'workstation', label: 'Poste', color: '#8B5CF6' },
            { type: 'unknown', label: 'Inconnu', color: '#6B7280' },
          ].map((item) => (
            <div key={item.type} className="flex items-center gap-2">
              <div
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: item.color }}
              />
              <span className="text-light-400 text-xs">{item.label}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Contrôles de zoom */}
      <div className="absolute bottom-4 right-4 flex flex-col gap-2">
        <button
          onClick={() => graphRef.current.zoomToFit(400, 50)}
          className="p-2 bg-dark-200/90 backdrop-blur-sm rounded-lg border border-dark-100 
                     hover:border-orange-500 text-white transition-all"
          title="Centrer"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="3" />
            <path d="M12 2v4M12 18v4M2 12h4M18 12h4" />
          </svg>
        </button>
        <button
          onClick={() => graphRef.current.zoom(graphRef.current.zoom() * 1.2, 400)}
          className="p-2 bg-dark-200/90 backdrop-blur-sm rounded-lg border border-dark-100 
                     hover:border-orange-500 text-white transition-all"
          title="Zoom +"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" />
            <path d="M21 21l-4.35-4.35M11 8v6M8 11h6" />
          </svg>
        </button>
        <button
          onClick={() => graphRef.current.zoom(graphRef.current.zoom() / 1.2, 400)}
          className="p-2 bg-dark-200/90 backdrop-blur-sm rounded-lg border border-dark-100 
                     hover:border-orange-500 text-white transition-all"
          title="Zoom -"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="11" cy="11" r="8" />
            <path d="M21 21l-4.35-4.35M8 11h6" />
          </svg>
        </button>
      </div>

      {/* Statistiques */}
      <div className="absolute top-4 left-4 bg-dark-200/90 backdrop-blur-sm rounded-lg p-3 border border-dark-100">
        <div className="space-y-1">
          <p className="text-white text-xs">
            <span className="text-light-400">Appareils:</span> {data.nodes.length}
          </p>
          <p className="text-white text-xs">
            <span className="text-light-400">Connexions:</span> {data.links?.length || 0}
          </p>
        </div>
      </div>

      {/* Tooltip du nœud survolé */}
      {hoveredNode && (
        <div className="absolute bottom-4 left-4 bg-dark-200/95 backdrop-blur-sm rounded-lg p-3 border border-orange-500 max-w-xs">
          <p className="text-white text-sm font-semibold">{hoveredNode.hostname || hoveredNode.id}</p>
          <p className="text-light-400 text-xs mt-1">IP: {hoveredNode.id}</p>
          <p className="text-light-400 text-xs">Type: {hoveredNode.device_type || 'unknown'}</p>
          <p className="text-light-400 text-xs">Statut: {hoveredNode.status || 'unknown'}</p>
          {hoveredNode.vendor && (
            <p className="text-light-400 text-xs">Fabricant: {hoveredNode.vendor}</p>
          )}
          {hoveredNode.open_ports?.length > 0 && (
            <div className="mt-2">
              <p className="text-light-400 text-xs">Ports ouverts:</p>
              <div className="flex flex-wrap gap-1 mt-1">
                {hoveredNode.open_ports.slice(0, 5).map((port, i) => (
                  <span key={i} className="text-xs bg-dark-300 px-1.5 py-0.5 rounded text-white">
                    {port.port}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TopologyGraph;