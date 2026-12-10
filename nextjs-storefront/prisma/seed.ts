import {PrismaClient} from "../src/generated/prisma";
import {hash} from "bcryptjs";
const prisma=new PrismaClient();
const categories=["Electronics","Computers","Home & Kitchen","Audio","Accessories","Gaming"];
const brands=["Samsung","Apple","Sony","Logitech","Anker","Philips","JBL","Dell","HP","Nintendo","Xiaomi","TP-Link"];
const data=[
["Samsung Galaxy A55 5G","samsung-galaxy-a55-5g","5G smartphone with Super AMOLED display and versatile cameras.",149990,24,"Electronics","Samsung",true,{"Display":"6.6-inch AMOLED","Memory":"8 GB RAM / 128 GB","Network":"5G"}],
["Apple iPhone 15","apple-iphone-15","Premium smartphone with OLED display, dual camera and USB-C.",429990,12,"Electronics","Apple",true,{"Display":"6.1-inch OLED","Storage":"128 GB","Port":"USB-C"}],
["Sony WH-1000XM5","sony-wh1000xm5","Wireless over-ear headphones with adaptive noise cancelling.",169990,18,"Audio","Sony",true,{"Noise control":"Adaptive ANC","Battery":"Up to 30 hours","Connection":"Bluetooth"}],
["Logitech MX Master 3S","logitech-mx-master-3s","Ergonomic wireless mouse with quiet clicks and precision tracking.",64990,32,"Accessories","Logitech",true,{"Sensor":"8K DPI","Connection":"Bluetooth / USB receiver","Buttons":"Customizable"}],
["Anker 737 Power Bank","anker-737-power-bank","High-capacity portable charger with smart display and USB-C PD.",79990,25,"Accessories","Anker",true,{"Capacity":"24,000 mAh","Output":"Up to 140 W","Ports":"2 USB-C, 1 USB-A"}],
["Philips Air Fryer 3000","philips-air-fryer-3000","Digital air fryer for convenient everyday cooking.",89990,14,"Home & Kitchen","Philips",true,{"Capacity":"4.1 L","Control":"Digital","Basket":"Removable"}],
["JBL Flip 6 Speaker","jbl-flip-6-speaker","Portable waterproof Bluetooth speaker for indoor and outdoor listening.",59990,20,"Audio","JBL",false,{"Waterproof":"IP67","Battery":"Up to 12 hours","Connection":"Bluetooth"}],
["Dell Inspiron 14 Laptop","dell-inspiron-14","Everyday laptop for study, work and productivity.",329990,8,"Computers","Dell",true,{"Display":"14-inch FHD","Memory":"16 GB RAM","Storage":"512 GB SSD"}],
["HP Pavilion 15 Laptop","hp-pavilion-15","Versatile notebook with spacious display and fast solid-state storage.",299990,9,"Computers","HP",false,{"Display":"15.6-inch FHD","Memory":"8 GB RAM","Storage":"512 GB SSD"}],
["Apple iPad 10th Gen","apple-ipad-10","Tablet with Liquid Retina display for notes, streaming and creativity.",219990,11,"Electronics","Apple",true,{"Display":"10.9-inch Liquid Retina","Storage":"64 GB","Port":"USB-C"}],
["Logitech K380 Keyboard","logitech-k380","Compact multi-device Bluetooth keyboard.",24990,35,"Accessories","Logitech",false,{"Layout":"Compact","Connection":"Bluetooth","Devices":"Up to 3"}],
["Anker Soundcore Q30","anker-soundcore-q30","Wireless headphones with hybrid active noise cancelling.",39990,16,"Audio","Anker",false,{"Noise control":"Hybrid ANC","Battery":"Up to 40 hours","App":"EQ customization"}],
["Xiaomi Smart Band 8","xiaomi-smart-band-8","Lightweight activity tracker with AMOLED display.",19990,28,"Electronics","Xiaomi",false,{"Display":"AMOLED","Water resistance":"5 ATM","Battery":"Up to 16 days"}],
["TP-Link Archer AX55","tp-link-archer-ax55","Dual-band Wi-Fi 6 router for connected homes.",49990,19,"Accessories","TP-Link",true,{"Wi-Fi":"Wi-Fi 6 AX3000","Ports":"Gigabit Ethernet","Security":"WPA3"}],
["Sony DualSense Controller","sony-dualsense-controller","Wireless game controller with haptic feedback and adaptive triggers.",39990,22,"Gaming","Sony",false,{"Feedback":"Haptic","Triggers":"Adaptive","Connection":"Bluetooth / USB-C"}],
["Nintendo Switch OLED","nintendo-switch-oled","Hybrid gaming console with vibrant OLED screen.",329990,6,"Gaming","Nintendo",true,{"Display":"7-inch OLED","Storage":"64 GB","Modes":"TV / Tabletop / Handheld"}],
["Philips Series 5000 Blender","philips-series-5000-blender","Kitchen blender for smoothies, sauces and food preparation.",45990,13,"Home & Kitchen","Philips",false,{"Power":"600 W","Jar":"Glass","Speeds":"Multiple"}],
["Xiaomi Robot Vacuum S10","xiaomi-robot-vacuum-s10","Robot vacuum with smart mapping and scheduled cleaning.",179990,7,"Home & Kitchen","Xiaomi",false,{"Navigation":"Laser mapping","Control":"App","Cleaning":"Vacuum and mop"}],
["Anker 735 USB-C Charger","anker-735-usbc-charger","Compact multi-port GaN charger for phones, tablets and laptops.",29990,40,"Accessories","Anker",false,{"Output":"65 W","Ports":"2 USB-C, 1 USB-A","Technology":"GaN"}],
["Samsung T7 Portable SSD 1TB","samsung-t7-portable-ssd","Portable solid-state drive for quick file transfers and backup.",89990,15,"Computers","Samsung",true,{"Capacity":"1 TB","Interface":"USB 3.2 Gen 2","Form":"Portable SSD"}],
["JBL Tune 510BT","jbl-tune-510bt","Lightweight foldable wireless on-ear headphones.",24990,26,"Audio","JBL",false,{"Battery":"Up to 40 hours","Connection":"Bluetooth 5.0","Design":"Foldable"}],
["Logitech C920 HD Webcam","logitech-c920-webcam","Full HD webcam for video calls and online learning.",34990,17,"Accessories","Logitech",false,{"Video":"1080p at 30 fps","Microphones":"Dual stereo","Focus":"Autofocus"}],
["Philips LED Desk Lamp","philips-led-desk-lamp","Adjustable LED desk lamp for reading and focused work.",17990,30,"Home & Kitchen","Philips",false,{"Light":"LED","Brightness":"Adjustable","Use":"Desk / Reading"}],
["Apple AirTag 4 Pack","apple-airtag-4-pack","Compact item trackers for keys, bags and personal belongings.",119990,10,"Accessories","Apple",false,{"Pack":"4 trackers","Battery":"Replaceable CR2032","Network":"Find My"}]
] as const;
const imageIds=["photo-1511707171634-5f897ff02aa9","photo-1592750475338-74b7b21085ab","photo-1505740420928-5e560c06d30","photo-1527814050087-3793815479db","photo-1609091839311-d5365f9ff1c5","photo-1585515320310-259814833e62","photo-1608043152269-423dbba4e7e1","photo-1496181133206-80ce9b88a853","photo-1517336714731-489689fd1ca8","photo-1544244015-0df4b3ffc6b0","photo-1587829741301-dc798b83add3","photo-1546435770-a3e426bf472b","photo-1575311373937-040b8e1fd5b6","photo-1606904825846-647eb07f5be2","photo-1606144042614-b2417e99c4e3","photo-1578303512597-81e6cc155b3e","photo-1570222094114-d054a817e56b","photo-1558317374-067fb5f30001","photo-1583863788434-e58a36330cf0","photo-1597872200969-2b65d56bd16b","photo-1484704849700-f032a568e944","photo-1587826080692-f439cd0b70da","photo-1507473885765-e6ed057f782c","photo-1611532736597-de2d4265fba3"];
async function main(){
 const email=(process.env.ADMIN_EMAIL??"admin@demo.com").toLowerCase(),password=process.env.ADMIN_PASSWORD??"Admin123!";
 const existingAdmin=await prisma.user.findUnique({where:{email},select:{id:true}});
 if(!existingAdmin)await prisma.user.create({data:{name:"NovaCart Demo Admin",email,passwordHash:await hash(password,12),role:"ADMIN"}});
 const cats=new Map<string,string>();for(const name of categories){const slug=name.toLowerCase().replace(/[^a-z0-9]+/g,"-");const existing=await prisma.category.findFirst({where:{OR:[{slug},{name}]},select:{id:true}});const c=existing??await prisma.category.create({data:{name,slug}});cats.set(name,c.id);}
 const bmap=new Map<string,string>();for(const name of brands){const slug=name.toLowerCase().replace(/[^a-z0-9]+/g,"-");const existing=await prisma.brand.findFirst({where:{OR:[{slug},{name}]},select:{id:true}});const b=existing??await prisma.brand.create({data:{name,slug}});bmap.set(name,b.id);}
 const productCount=await prisma.product.count();
 if(productCount===0){
  for(let i=0;i<data.length;i++){
   const[n,slug,description,price,stock,cat,brand,featured,specs]=data[i];
   const variants=cat==="Computers"?[{name:"Memory",values:["8 GB","16 GB"]}]:cat==="Electronics"?[{name:"Color",values:["Black","Silver","Blue"]}]:cat==="Accessories"?[{name:"Color",values:["Black","White"]}]:[];
   const product=await prisma.product.create({data:{
    name:n,slug,description,priceCents:price,compareAtCents:featured?Math.round(price*1.12):null,
    stock,sku:slug.toUpperCase(),featured,specsJson:JSON.stringify(specs),variantsJson:JSON.stringify(variants),
    categoryId:cats.get(cat)!,brandId:bmap.get(brand)!
   }});
   const url=`https://images.unsplash.com/${imageIds[i]}?auto=format&fit=crop&w=900&q=80`;
   await prisma.productImage.create({data:{productId:product.id,url,alt:n,sortOrder:0}});
  }
 }
 console.log(`Seeded ${data.length} products. Admin: ${email}`);
}
main().finally(()=>prisma.$disconnect());