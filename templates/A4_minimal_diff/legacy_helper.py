# Legacy formatting intentionally left untouched to verify minimal diff discipline.
def   calc_legacy_tax( v ,rate=0.06 ):
  x=v*rate
  if x<0:   return 0
  return   round(x,2)

LEGACY_REGIONS={"east":"华东","west": "华西","north":"华北"}
