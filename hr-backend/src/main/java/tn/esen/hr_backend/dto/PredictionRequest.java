
package tn.esen.hr_backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public class PredictionRequest {

    @JsonProperty("daily_rate")
    private double dailyRate;

    @JsonProperty("monthly_income")
    private double monthlyIncome;

    @JsonProperty("hourly_rate")
    private double hourlyRate;

    @JsonProperty("performance_rating")
    private int performanceRating;

    @JsonProperty("environment_satisfaction")
    private int environmentSatisfaction;

    @JsonProperty("job_satisfaction")
    private int jobSatisfaction;

    @JsonProperty("job_involvement")
    private int jobInvolvement;

    @JsonProperty("relationship_satisfaction")
    private int relationshipSatisfaction;

    @JsonProperty("total_working_years")
    private int totalWorkingYears;

    @JsonProperty("years_since_last_promotion")
    private int yearsSinceLastPromotion;

    @JsonProperty("num_companies_worked")
    private int numCompaniesWorked;

    @JsonProperty("years_in_current_role")
    private int yearsInCurrentRole;

    @JsonProperty("job_level_numeric")
    private int jobLevelNumeric;

    public double getDailyRate() { return dailyRate; }
    public void setDailyRate(double dailyRate) { this.dailyRate = dailyRate; }

    public double getMonthlyIncome() { return monthlyIncome; }
    public void setMonthlyIncome(double monthlyIncome) { this.monthlyIncome = monthlyIncome; }

    public double getHourlyRate() { return hourlyRate; }
    public void setHourlyRate(double hourlyRate) { this.hourlyRate = hourlyRate; }

    public int getPerformanceRating() { return performanceRating; }
    public void setPerformanceRating(int performanceRating) { this.performanceRating = performanceRating; }

    public int getEnvironmentSatisfaction() { return environmentSatisfaction; }
    public void setEnvironmentSatisfaction(int environmentSatisfaction) { this.environmentSatisfaction = environmentSatisfaction; }

    public int getJobSatisfaction() { return jobSatisfaction; }
    public void setJobSatisfaction(int jobSatisfaction) { this.jobSatisfaction = jobSatisfaction; }

    public int getJobInvolvement() { return jobInvolvement; }
    public void setJobInvolvement(int jobInvolvement) { this.jobInvolvement = jobInvolvement; }

    public int getRelationshipSatisfaction() { return relationshipSatisfaction; }
    public void setRelationshipSatisfaction(int relationshipSatisfaction) { this.relationshipSatisfaction = relationshipSatisfaction; }

    public int getTotalWorkingYears() { return totalWorkingYears; }
    public void setTotalWorkingYears(int totalWorkingYears) { this.totalWorkingYears = totalWorkingYears; }

    public int getYearsSinceLastPromotion() { return yearsSinceLastPromotion; }
    public void setYearsSinceLastPromotion(int yearsSinceLastPromotion) { this.yearsSinceLastPromotion = yearsSinceLastPromotion; }

    public int getNumCompaniesWorked() { return numCompaniesWorked; }
    public void setNumCompaniesWorked(int numCompaniesWorked) { this.numCompaniesWorked = numCompaniesWorked; }

    public int getYearsInCurrentRole() { return yearsInCurrentRole; }
    public void setYearsInCurrentRole(int yearsInCurrentRole) { this.yearsInCurrentRole = yearsInCurrentRole; }

    public int getJobLevelNumeric() { return jobLevelNumeric; }
    public void setJobLevelNumeric(int jobLevelNumeric) { this.jobLevelNumeric = jobLevelNumeric; }
}
