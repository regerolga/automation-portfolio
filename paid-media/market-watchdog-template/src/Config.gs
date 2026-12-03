/**
 * Market-relative watchdog — configuration.
 *
 * The account is read through its naming convention, so the convention is
 * the first thing to adapt. Everything else has a sensible default.
 */
const CONFIG = {
  /**
   * Naming convention. Tokens are split on SEPARATOR and mapped by position.
   * Example campaign: DE_core_leads_bofu
   * Example ad:       DE_202606_SpeedProof_video_BookDemo
   * A name with the wrong number of tokens is reported in DATA_QUALITY and
   * left out of the analysis instead of being guessed.
   */
  SEPARATOR: '_',
  CAMPAIGN_FIELDS: ['market', 'product', 'objective', 'funnel'],
  AD_FIELDS: ['market', 'month', 'concept', 'format', 'cta'],

  // Only these campaign objectives produce qualified leads and get a cost per qualified lead.
  LEAD_OBJECTIVES: ['leads'],

  // Values in the country column that mean "not filled in".
  UNKNOWN_COUNTRY: ['', 'unknown', '-', 'n/a'],

  /**
   * Reference = rolling median cost per qualified lead of the market's own
   * concept cells over the last REFERENCE_WINDOW_MONTHS (current month included).
   * A cell needs MIN_CELL_QUALIFIED to count towards the median.
   * Markets differ several-fold in cost, so a cell is never compared with a global benchmark.
   */
  REFERENCE_WINDOW_MONTHS: 3,
  MIN_CELL_QUALIFIED: 5,

  /**
   * Volume threshold: a cell is judged only after it has spent what
   * MIN_QUALIFIED_TO_JUDGE qualified leads cost at the market's reference rate.
   * Below that it is "learning", whatever its cost looks like.
   */
  MIN_QUALIFIED_TO_JUDGE: 20,

  // Cost per qualified lead relative to the market reference.
  WATCH_RATIO: 1.5,
  OVER_RATIO: 2.0,

  // Concept choice looks at this many closed months before the current one.
  CHOICE_WINDOW_MONTHS: 3,

  SHEETS: {
    RAW: 'RAW_ADS',          // date | campaign_name | ad_name | country | spend | leads | qualified
    CONTROL: 'CONTROL',
    CHOICE: 'CONCEPT_CHOICE',
    QUALITY: 'DATA_QUALITY',
    DECISIONS: 'DECISION_LOG', // written by people, never cleared by the script
    LOG: 'RUN_LOG',
  },

  TRIGGER_HOUR: 7,

  // Script Property with an e-mail address for the alert. Empty = no e-mail.
  ALERT_EMAIL_PROP: 'ALERT_EMAIL',
};
