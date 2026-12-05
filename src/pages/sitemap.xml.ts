import type { APIRoute } from 'astro';
import { RESEARCH_DATA } from '../data/researchData';

const xmlEscape = (value: string) => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');

export const GET: APIRoute = ({ site }) => {
  const root = new URL(import.meta.env.BASE_URL, site);
  const paths = ['', 'cv/', 'research/', 'work/', 'journey/', 'recognition/', 'playground/', ...RESEARCH_DATA.caseStudies.map(({ id }) => 'projects/' + id + '/')];
  const urls = paths.map(path => '  <url><loc>' + xmlEscape(new URL(path, root).href) + '</loc></url>');
  return new Response([
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ...urls,
    '</urlset>',
  ].join('\n'), { headers: { 'Content-Type': 'application/xml; charset=UTF-8' } });
};
