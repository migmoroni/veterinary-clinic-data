SELECT 'breedClassificationTaxonAncestor' AS witness, count(*) AS count
FROM entities b JOIN references_found level ON level.owner=b.id
JOIN references_found taxon ON taxon.owner=level.target
JOIN references_found ancestor ON ancestor.owner=taxon.target
WHERE b.profile='life.entry' AND level.pointer='$.data.classification.id'
  AND taxon.pointer='$.data.taxonId' AND ancestor.pointer='$.data.parentNameUsageID'
UNION ALL
SELECT 'meshAcrossDomains', count(*)
FROM references_found r JOIN entities a ON a.id=r.owner JOIN entities b ON b.id=r.target
WHERE a.profile='knowledge.mesh-concept' AND b.profile='knowledge.mesh-concept'
  AND contains(a.file, '/conditions/') <> contains(b.file, '/conditions/')
UNION ALL
SELECT 'productSubstance', count(*)
FROM references_found r JOIN entities a ON a.id=r.owner JOIN entities b ON b.id=r.target
WHERE a.profile='catalog.product' AND b.profile='substance.definition'
UNION ALL
SELECT 'clinicalProduct', count(*)
FROM references_found r JOIN entities a ON a.id=r.owner JOIN entities b ON b.id=r.target
WHERE a.profile='clinical.protocol' AND b.profile='catalog.product'
UNION ALL
SELECT 'regulatoryAuthority', count(*)
FROM references_found r JOIN entities a ON a.id=r.owner JOIN entities b ON b.id=r.target
WHERE a.profile='catalog.regulatory-concept' AND b.profile='catalog.organization';
