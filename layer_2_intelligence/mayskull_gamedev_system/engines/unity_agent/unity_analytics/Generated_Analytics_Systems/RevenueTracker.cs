using UnityEngine;
using System;
using System.Collections.Generic;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Tracks in-app purchases and monetization
    /// Features: IAP tracking, revenue reporting, conversion funnels, LTV calculation
    /// Example: TrackPurchase("coin_pack_large", 9.99f, "USD");
    /// </summary>
    public class RevenueTracker : MonoBehaviour
    {
        [Header("Configuration")]
        [SerializeField] private bool enableRevenueTracking = true;
        [SerializeField] private string defaultCurrency = "USD";

        [Header("Store Configuration")]
        [SerializeField] private string storeType = ""; // "apple", "google", "steam", etc.

        private float totalRevenue = 0f;
        private int totalPurchases = 0;
        private Dictionary<string, ProductData> productStats = new Dictionary<string, ProductData>();
        private DateTime firstPurchaseTime;
        private bool hasFirstPurchase = false;

        private void Start()
        {
            LoadRevenueData();
        }

        #region Purchase Tracking

        /// <summary>
        /// Track a completed purchase
        /// Example: TrackPurchase("coin_pack_100", 0.99f, "USD", "shop_coins");
        /// </summary>
        public void TrackPurchase(string productId, float price, string currency = null, string location = "")
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            // Record first purchase
            if (!hasFirstPurchase)
            {
                firstPurchaseTime = DateTime.UtcNow;
                hasFirstPurchase = true;

                AnalyticsManager.Instance?.TrackEvent("first_purchase", new Dictionary<string, object>
                {
                    { "product_id", productId },
                    { "price", price },
                    { "currency", currency },
                    { "location", location }
                });
            }

            // Update totals
            totalRevenue += price;
            totalPurchases++;

            // Update product stats
            if (!productStats.ContainsKey(productId))
            {
                productStats[productId] = new ProductData { productId = productId };
            }
            productStats[productId].RecordPurchase(price);

            // Track purchase event
            AnalyticsManager.Instance?.TrackEvent("purchase", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "currency", currency },
                { "location", location },
                { "total_purchases", totalPurchases },
                { "total_revenue", totalRevenue }
            });

#if UNITY_ANALYTICS
            // Track with Unity Analytics
            var unityPurchase = new UnityEngine.Analytics.AnalyticsEventParam[]
            {
                new UnityEngine.Analytics.AnalyticsEventParam("productId", productId),
                new UnityEngine.Analytics.AnalyticsEventParam("amount", price),
                new UnityEngine.Analytics.AnalyticsEventParam("currency", currency)
            };
#endif

            SaveRevenueData();
            Debug.Log($"[RevenueTracker] Purchase tracked: {productId} for {price} {currency}");
        }

        /// <summary>
        /// Track purchase initiated (for funnel tracking)
        /// </summary>
        public void TrackPurchaseInitiated(string productId, float price, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("purchase_initiated", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "currency", currency }
            });
        }

        /// <summary>
        /// Track purchase failed
        /// </summary>
        public void TrackPurchaseFailed(string productId, string reason, float price = 0f)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("purchase_failed", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price },
                { "reason", reason }
            });
        }

        /// <summary>
        /// Track purchase cancelled by user
        /// </summary>
        public void TrackPurchaseCancelled(string productId, float price = 0f)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("purchase_cancelled", new Dictionary<string, object>
            {
                { "product_id", productId },
                { "price", price }
            });
        }

        #endregion

        #region Virtual Currency

        /// <summary>
        /// Track virtual currency earned
        /// </summary>
        public void TrackVirtualCurrencyEarned(string currencyType, int amount, string source)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("virtual_currency_earned", new Dictionary<string, object>
            {
                { "currency_type", currencyType },
                { "amount", amount },
                { "source", source }
            });
        }

        /// <summary>
        /// Track virtual currency spent
        /// </summary>
        public void TrackVirtualCurrencySpent(string currencyType, int amount, string itemId, string itemType)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("virtual_currency_spent", new Dictionary<string, object>
            {
                { "currency_type", currencyType },
                { "amount", amount },
                { "item_id", itemId },
                { "item_type", itemType }
            });
        }

        #endregion

        #region Ad Revenue

        /// <summary>
        /// Track ad impression
        /// </summary>
        public void TrackAdImpression(string adNetwork, string adType, string placement, float revenue = 0f)
        {
            if (!enableRevenueTracking) return;

            var eventParams = new Dictionary<string, object>
            {
                { "ad_network", adNetwork },
                { "ad_type", adType },
                { "placement", placement }
            };

            if (revenue > 0)
            {
                eventParams["revenue"] = revenue;
                totalRevenue += revenue;
            }

            AnalyticsManager.Instance?.TrackEvent("ad_impression", eventParams);
        }

        /// <summary>
        /// Track rewarded ad watched
        /// </summary>
        public void TrackRewardedAdWatched(string adNetwork, string placement, string rewardType, int rewardAmount)
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("rewarded_ad_watched", new Dictionary<string, object>
            {
                { "ad_network", adNetwork },
                { "placement", placement },
                { "reward_type", rewardType },
                { "reward_amount", rewardAmount }
            });
        }

        #endregion

        #region Subscription Tracking

        /// <summary>
        /// Track subscription started
        /// </summary>
        public void TrackSubscriptionStarted(string subscriptionId, float price, string period, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("subscription_started", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "price", price },
                { "period", period },
                { "currency", currency }
            });

            // Track as purchase
            TrackPurchase(subscriptionId, price, currency, "subscription");
        }

        /// <summary>
        /// Track subscription renewed
        /// </summary>
        public void TrackSubscriptionRenewed(string subscriptionId, float price, string currency = null)
        {
            if (!enableRevenueTracking) return;

            if (currency == null) currency = defaultCurrency;

            AnalyticsManager.Instance?.TrackEvent("subscription_renewed", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "price", price },
                { "currency", currency }
            });

            TrackPurchase(subscriptionId, price, currency, "subscription_renewal");
        }

        /// <summary>
        /// Track subscription cancelled
        /// </summary>
        public void TrackSubscriptionCancelled(string subscriptionId, string reason = "")
        {
            if (!enableRevenueTracking) return;

            AnalyticsManager.Instance?.TrackEvent("subscription_cancelled", new Dictionary<string, object>
            {
                { "subscription_id", subscriptionId },
                { "reason", reason }
            });
        }

        #endregion

        #region Analytics and Reporting

        /// <summary>
        /// Get total revenue
        /// </summary>
        public float GetTotalRevenue()
        {
            return totalRevenue;
        }

        /// <summary>
        /// Get total purchases
        /// </summary>
        public int GetTotalPurchases()
        {
            return totalPurchases;
        }

        /// <summary>
        /// Get average revenue per purchase (ARPU)
        /// </summary>
        public float GetAverageRevenuePerPurchase()
        {
            return totalPurchases > 0 ? totalRevenue / totalPurchases : 0f;
        }

        /// <summary>
        /// Calculate estimated lifetime value (LTV)
        /// Simple calculation based on current revenue and days since install
        /// </summary>
        public float CalculateLTV(int daysSinceInstall)
        {
            if (daysSinceInstall <= 0) return 0f;

            // Simple LTV projection: current revenue / days * 365
            float dailyRevenue = totalRevenue / daysSinceInstall;
            return dailyRevenue * 365f;
        }

        /// <summary>
        /// Check if user is a paying user
        /// </summary>
        public bool IsPayingUser()
        {
            return totalPurchases > 0;
        }

        /// <summary>
        /// Get time to first purchase in days
        /// </summary>
        public float GetTimeToFirstPurchase()
        {
            if (!hasFirstPurchase) return -1f;

            var installDate = DateTime.Parse(PlayerPrefs.GetString("Analytics_InstallDate", DateTime.UtcNow.ToString()));
            return (float)(firstPurchaseTime - installDate).TotalDays;
        }

        /// <summary>
        /// Get product statistics
        /// </summary>
        public ProductData GetProductStats(string productId)
        {
            return productStats.ContainsKey(productId) ? productStats[productId] : null;
        }

        /// <summary>
        /// Report revenue summary
        /// </summary>
        public void ReportRevenueSummary()
        {
            AnalyticsManager.Instance?.TrackEvent("revenue_summary", new Dictionary<string, object>
            {
                { "total_revenue", totalRevenue },
                { "total_purchases", totalPurchases },
                { "arpu", GetAverageRevenuePerPurchase() },
                { "is_paying_user", IsPayingUser() }
            });
        }

        #endregion

        #region Persistence

        private void SaveRevenueData()
        {
            PlayerPrefs.SetFloat("Revenue_Total", totalRevenue);
            PlayerPrefs.SetInt("Revenue_Purchases", totalPurchases);
            
            if (hasFirstPurchase)
            {
                PlayerPrefs.SetString("Revenue_FirstPurchase", firstPurchaseTime.ToString("o"));
            }

            PlayerPrefs.Save();
        }

        private void LoadRevenueData()
        {
            totalRevenue = PlayerPrefs.GetFloat("Revenue_Total", 0f);
            totalPurchases = PlayerPrefs.GetInt("Revenue_Purchases", 0);

            string firstPurchaseStr = PlayerPrefs.GetString("Revenue_FirstPurchase", "");
            if (!string.IsNullOrEmpty(firstPurchaseStr))
            {
                firstPurchaseTime = DateTime.Parse(firstPurchaseStr);
                hasFirstPurchase = true;
            }
        }

        #endregion

        #region Data Classes

        [Serializable]
        public class ProductData
        {
            public string productId;
            public int purchaseCount = 0;
            public float totalRevenue = 0f;
            public DateTime lastPurchaseTime;

            public void RecordPurchase(float price)
            {
                purchaseCount++;
                totalRevenue += price;
                lastPurchaseTime = DateTime.UtcNow;
            }

            public float GetAveragePrice()
            {
                return purchaseCount > 0 ? totalRevenue / purchaseCount : 0f;
            }
        }

        #endregion
    }
}