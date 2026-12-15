
package tn.esen.hr_backend.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public class PredictionResponse {

    @JsonProperty("model_name")
    private String modelName;

    @JsonProperty("attrition_score")
    private double attritionScore;

    @JsonProperty("threshold")
    private double threshold;

    @JsonProperty("prediction")
    private String prediction;

    @JsonProperty("explanation")
    private String explanation;

    @JsonProperty("disclaimer")
    private String disclaimer;

    public String getModelName() {
        return modelName;
    }

    public void setModelName(String modelName) {
        this.modelName = modelName;
    }

    public double getAttritionScore() {
        return attritionScore;
    }

    public void setAttritionScore(double attritionScore) {
        this.attritionScore = attritionScore;
    }

    public double getThreshold() {
        return threshold;
    }

    public void setThreshold(double threshold) {
        this.threshold = threshold;
    }

    public String getPrediction() {
        return prediction;
    }

    public void setPrediction(String prediction) {
        this.prediction = prediction;
    }

    public String getExplanation() {
        return explanation;
    }

    public void setExplanation(String explanation) {
        this.explanation = explanation;
    }

    public String getDisclaimer() {
        return disclaimer;
    }

    public void setDisclaimer(String disclaimer) {
        this.disclaimer = disclaimer;
    }
}
