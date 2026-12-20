// Les 17 variables du modèle de prédiction, avec leurs libellés et limites.
export const ROLES = [
  "Healthcare Representative", "Human Resources", "Laboratory Technician", "Manager",
  "Manufacturing Director", "Research Director", "Research Scientist", "Sales Executive", "Sales Representative",
];

export const SELECTS = [
  { name: "OverTime", label: "Heures supplémentaires", options: ["No", "Yes"] },
  { name: "BusinessTravel", label: "Déplacements", options: ["Non-Travel", "Travel_Rarely", "Travel_Frequently"] },
  { name: "JobRole", label: "Poste", options: ROLES },
];

export const NUMBERS = [
  { name: "JobLevel", label: "Niveau de poste (1-5)", min: 1, max: 5 },
  { name: "MonthlyIncome", label: "Salaire mensuel", min: 0, max: 1000000 },
  { name: "StockOptionLevel", label: "Stock options (0-3)", min: 0, max: 3 },
  { name: "JobSatisfaction", label: "Satisfaction au travail (1-4)", min: 1, max: 4 },
  { name: "EnvironmentSatisfaction", label: "Satisfaction environnement (1-4)", min: 1, max: 4 },
  { name: "JobInvolvement", label: "Implication (1-4)", min: 1, max: 4 },
  { name: "WorkLifeBalance", label: "Équilibre vie pro/perso (1-4)", min: 1, max: 4 },
  { name: "NumCompaniesWorked", label: "Entreprises précédentes", min: 0, max: 20 },
  { name: "TotalWorkingYears", label: "Années d'expérience totale", min: 0, max: 50 },
  { name: "YearsAtCompany", label: "Années dans l'entreprise", min: 0, max: 50 },
  { name: "YearsInCurrentRole", label: "Années dans le poste actuel", min: 0, max: 50 },
  { name: "YearsSinceLastPromotion", label: "Années depuis la dernière promotion", min: 0, max: 50 },
  { name: "YearsWithCurrManager", label: "Années avec le manager actuel", min: 0, max: 50 },
  { name: "DistanceFromHome", label: "Distance domicile-travail (km)", min: 0, max: 100 },
];

export const DEFAULTS = {
  OverTime: "No", BusinessTravel: "Travel_Rarely", JobRole: "Sales Executive",
  JobLevel: 2, MonthlyIncome: 5000, StockOptionLevel: 1, JobSatisfaction: 3, EnvironmentSatisfaction: 3,
  JobInvolvement: 3, WorkLifeBalance: 3, NumCompaniesWorked: 2, TotalWorkingYears: 8, YearsAtCompany: 5,
  YearsInCurrentRole: 3, YearsSinceLastPromotion: 1, YearsWithCurrManager: 3, DistanceFromHome: 8,
};
