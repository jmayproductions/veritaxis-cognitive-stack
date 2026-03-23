"""SMCMS data loader — 7 platforms, 6 algorithm scores each.

Pre-computed scores (components / 3, rounded to 2dp):
  twitter_x:  PCI=71.67 HIGH  CCI=70.0 HIGH   ACS=65.0 HIGH  DIS=77.67 CRITICAL  DOLS=65.0 HIGH    CPDS=72.33 HIGH
  youtube:    PCI=82.33 MONO  CCI=77.67 ELITE  ACS=87.67 TOT  DIS=85.0  CRITICAL  DOLS=72.33 HIGH   CPDS=80.0  CRITICAL
  facebook:   PCI=75.0  HIGH  CCI=60.0  HIGH   ACS=70.0  HIGH DIS=68.33 HIGH      DOLS=80.0  TOTAL   CPDS=65.0  HIGH
  tiktok:     PCI=77.67 MONO  CCI=82.33 ELITE  ACS=92.33 TOT  DIS=75.0  HIGH      DOLS=67.67 HIGH   CPDS=72.33 HIGH
  instagram:  PCI=62.33 HIGH  CCI=65.0  HIGH   ACS=72.33 HIGH DIS=58.33 HIGH      DOLS=60.0  HIGH   CPDS=58.33 HIGH
  reddit:     PCI=35.0  MOD   CCI=41.67 MOD    ACS=45.0  MOD  DIS=38.33 MOD       DOLS=45.0  MOD    CPDS=31.67 MOD
  substack:   PCI=17.67 FRAG  CCI=21.67 DIST   ACS=20.0  LOW  DIS=28.33 MOD       DOLS=25.0  OPEN   CPDS=20.0  DIV
"""
from .models import (
    SMCMSRegistry, PlatformRecord, PCIRecord, CCIRecord, ACSRecord,
    DISRecord, DOLSRecord, CPDSRecord, PlatformType,
)


def _seed_twitter_x(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="twitter_x",
        name="Twitter/X",
        platform_type=PlatformType.SOCIAL,
        founded=2006,
        description="Real-time social platform with high deplatforming risk and significant algorithmic control",
    )
    pci  = PCIRecord(attention_share=72.0, revenue_share=68.0, content_volume_share=75.0)
    cci  = CCIRecord(top_creator_reach=70.0, influencer_concentration=72.0, elite_dominance=68.0)
    acs  = ACSRecord(discovery_rate=65.0, algo_amplification=68.0, feed_algorithm_weight=62.0)
    dis  = DISRecord(platform_dependency=78.0, audience_concentration=75.0, revenue_dependency=80.0)
    dols = DOLSRecord(data_portability_score=65.0, api_restriction=68.0, audience_lock=62.0)
    cpds = CPDSRecord(traffic_concentration=72.0, revenue_concentration=75.0, substitute_difficulty=70.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_youtube(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="youtube",
        name="YouTube",
        platform_type=PlatformType.VIDEO,
        founded=2005,
        description="Dominant video monopoly with total algorithmic control and critical dependency risk",
    )
    pci  = PCIRecord(attention_share=82.0, revenue_share=85.0, content_volume_share=80.0)
    cci  = CCIRecord(top_creator_reach=78.0, influencer_concentration=80.0, elite_dominance=75.0)
    acs  = ACSRecord(discovery_rate=88.0, algo_amplification=90.0, feed_algorithm_weight=85.0)
    dis  = DISRecord(platform_dependency=85.0, audience_concentration=82.0, revenue_dependency=88.0)
    dols = DOLSRecord(data_portability_score=72.0, api_restriction=75.0, audience_lock=70.0)
    cpds = CPDSRecord(traffic_concentration=80.0, revenue_concentration=82.0, substitute_difficulty=78.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_facebook(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="facebook",
        name="Facebook / Meta",
        platform_type=PlatformType.SOCIAL,
        founded=2004,
        description="Legacy social platform with maximum data lock-in and strong algorithmic gatekeeping",
    )
    pci  = PCIRecord(attention_share=75.0, revenue_share=78.0, content_volume_share=72.0)
    cci  = CCIRecord(top_creator_reach=60.0, influencer_concentration=62.0, elite_dominance=58.0)
    acs  = ACSRecord(discovery_rate=70.0, algo_amplification=72.0, feed_algorithm_weight=68.0)
    dis  = DISRecord(platform_dependency=68.0, audience_concentration=65.0, revenue_dependency=72.0)
    dols = DOLSRecord(data_portability_score=80.0, api_restriction=82.0, audience_lock=78.0)
    cpds = CPDSRecord(traffic_concentration=65.0, revenue_concentration=68.0, substitute_difficulty=62.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_tiktok(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="tiktok",
        name="TikTok",
        platform_type=PlatformType.VIDEO,
        founded=2016,
        description="Fastest-growing monopoly with highest algorithmic control and elite creator capture",
    )
    pci  = PCIRecord(attention_share=78.0, revenue_share=75.0, content_volume_share=80.0)
    cci  = CCIRecord(top_creator_reach=82.0, influencer_concentration=85.0, elite_dominance=80.0)
    acs  = ACSRecord(discovery_rate=92.0, algo_amplification=95.0, feed_algorithm_weight=90.0)
    dis  = DISRecord(platform_dependency=75.0, audience_concentration=78.0, revenue_dependency=72.0)
    dols = DOLSRecord(data_portability_score=68.0, api_restriction=70.0, audience_lock=65.0)
    cpds = CPDSRecord(traffic_concentration=72.0, revenue_concentration=70.0, substitute_difficulty=75.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_instagram(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="instagram",
        name="Instagram",
        platform_type=PlatformType.SOCIAL,
        founded=2010,
        description="Visual social platform with high algorithmic control and significant creator dependency",
    )
    pci  = PCIRecord(attention_share=62.0, revenue_share=65.0, content_volume_share=60.0)
    cci  = CCIRecord(top_creator_reach=65.0, influencer_concentration=68.0, elite_dominance=62.0)
    acs  = ACSRecord(discovery_rate=72.0, algo_amplification=75.0, feed_algorithm_weight=70.0)
    dis  = DISRecord(platform_dependency=58.0, audience_concentration=55.0, revenue_dependency=62.0)
    dols = DOLSRecord(data_portability_score=60.0, api_restriction=62.0, audience_lock=58.0)
    cpds = CPDSRecord(traffic_concentration=58.0, revenue_concentration=55.0, substitute_difficulty=62.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_reddit(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="reddit",
        name="Reddit",
        platform_type=PlatformType.DISCUSSION,
        founded=2005,
        description="Community discussion platform with moderate concentration and relatively open ecosystem",
    )
    pci  = PCIRecord(attention_share=35.0, revenue_share=32.0, content_volume_share=38.0)
    cci  = CCIRecord(top_creator_reach=42.0, influencer_concentration=38.0, elite_dominance=45.0)
    acs  = ACSRecord(discovery_rate=45.0, algo_amplification=42.0, feed_algorithm_weight=48.0)
    dis  = DISRecord(platform_dependency=38.0, audience_concentration=35.0, revenue_dependency=42.0)
    dols = DOLSRecord(data_portability_score=45.0, api_restriction=42.0, audience_lock=48.0)
    cpds = CPDSRecord(traffic_concentration=32.0, revenue_concentration=28.0, substitute_difficulty=35.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def _seed_substack(r: SMCMSRegistry):
    plat = PlatformRecord(
        platform_id="substack",
        name="Substack",
        platform_type=PlatformType.NEWSLETTER,
        founded=2017,
        description="Independent newsletter platform with fragmented market share and low algorithmic control",
    )
    pci  = PCIRecord(attention_share=18.0, revenue_share=15.0, content_volume_share=20.0)
    cci  = CCIRecord(top_creator_reach=22.0, influencer_concentration=18.0, elite_dominance=25.0)
    acs  = ACSRecord(discovery_rate=20.0, algo_amplification=18.0, feed_algorithm_weight=22.0)
    dis  = DISRecord(platform_dependency=28.0, audience_concentration=25.0, revenue_dependency=32.0)
    dols = DOLSRecord(data_portability_score=25.0, api_restriction=22.0, audience_lock=28.0)
    cpds = CPDSRecord(traffic_concentration=20.0, revenue_concentration=18.0, substitute_difficulty=22.0)
    r.add(plat, pci, cci, acs, dis, dols, cpds)


def populate_smcms_registry(r: SMCMSRegistry) -> SMCMSRegistry:
    _seed_twitter_x(r)
    _seed_youtube(r)
    _seed_facebook(r)
    _seed_tiktok(r)
    _seed_instagram(r)
    _seed_reddit(r)
    _seed_substack(r)
    return r
