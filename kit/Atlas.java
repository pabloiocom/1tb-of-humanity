import java.io.File;
import javax.swing.*;
import org.mapsforge.map.awt.graphics.AwtGraphicFactory;
import org.mapsforge.map.awt.view.MapView;
import org.mapsforge.map.layer.cache.InMemoryTileCache;
import org.mapsforge.map.layer.renderer.TileRendererLayer;
import org.mapsforge.map.reader.MapFile;
import org.mapsforge.map.rendertheme.internal.MapsforgeThemes;
import org.mapsforge.core.model.LatLong;
class Atlas {
 public static void main(String[] args) {
  File file=new File(args[0]);
  MapFile data=new MapFile(file);
  if(args.length>1){System.out.println(data.boundingBox());data.close();return;}
  SwingUtilities.invokeLater(()->{
   MapView map=new MapView();
   var pos=map.getModel().mapViewPosition;
   var layer=new TileRendererLayer(new InMemoryTileCache(256),data,pos,AwtGraphicFactory.INSTANCE);
   layer.setXmlRenderTheme(MapsforgeThemes.DEFAULT);
   map.getLayerManager().getLayers().add(layer);
   pos.setCenter(data.boundingBox().getCenterPoint());pos.setZoomLevel((byte)6);
   JFrame frame=new JFrame("Offline map   •   "+file.getName());
   JPanel buttons=new JPanel();
   JButton minus=new JButton("−"), plus=new JButton("+"), go=new JButton("Go to latitude, longitude");
   minus.addActionListener(e->pos.zoomOut()); plus.addActionListener(e->pos.zoomIn());
   go.addActionListener(e->{String s=JOptionPane.showInputDialog(frame,"Latitude, longitude (decimal degrees)"); if(s==null)return;
    try{String[] a=s.split(","); LatLong ll=new LatLong(Double.parseDouble(a[0]),Double.parseDouble(a[1]));
     if(!data.boundingBox().contains(ll))throw new IllegalArgumentException();
     pos.setCenter(ll);pos.setZoomLevel((byte)14);
    }catch(Exception ex){JOptionPane.showMessageDialog(frame,"Use coordinates inside this map.");}});
   buttons.add(minus);buttons.add(plus);buttons.add(go);buttons.add(new JLabel("Drag to move   •   © OpenStreetMap contributors (ODbL)"));
   frame.add(buttons,"South");frame.add(map,"Center");frame.setSize(1000,720);
   frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);frame.setVisible(true);
  });
 }
}
