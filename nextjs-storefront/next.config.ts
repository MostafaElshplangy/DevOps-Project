import type {NextConfig} from "next";
const config:NextConfig={output:"standalone",images:{remotePatterns:[{protocol:"https",hostname:"images.unsplash.com"},{protocol:"https",hostname:"placehold.co"}]}};
export default config;